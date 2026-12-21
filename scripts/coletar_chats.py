#!/usr/bin/env python3
"""
coletar_chats.py — Coletor determinístico de delta das Estações (Estação 0 — Orquestrador).

Opera em 2 camadas:
1. Camada Universal (qualquer IDE/agente): lista arquivos .md/.json/.tsv modificados no workspace
   desde o último cursor salvo em docs/.sync_cursor.json.
2. Camada Antigravity Local (opcional): tenta consultar ConversationService/ListConversations
   via HTTP+JSON e lê somente o delta enxuto dos transcript.jsonl de conversas irmãs
   pertencentes ao mesmo workspace.

Uso:
  python scripts/coletar_chats.py                 # Gera relatório delta (somente leitura)
  python scripts/coletar_chats.py --commit-cursor # Salva novo cursor após consolidação
  python scripts/coletar_chats.py --hours 72      # Sobrescreve janela de busca (em horas)
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import pathlib
import re
import sys
import urllib.error
import urllib.request
from typing import Any

WORKSPACE_ROOT = pathlib.Path(__file__).resolve().parent.parent
CURSOR_FILE = WORKSPACE_ROOT / "docs" / ".sync_cursor.json"

WATCH_DIRS = [
    "docs",
    "estrategia",
    "lancamento",
    "episodios",
    "sagas",
    ".agents/skills",
]
WATCH_EXTS = {".md", ".json", ".tsv"}
IGNORED_FILES = {".sync_cursor.json", "studio.json", "youtube_client_secret.json", "youtube_token.json"}


def utc_now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def load_cursor(default_hours: int) -> dict[str, Any]:
    if CURSOR_FILE.exists():
        try:
            return json.loads(CURSOR_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    since = (utc_now() - dt.timedelta(hours=default_hours)).isoformat()
    return {"last_sync_utc": since, "seen_transcript_lines": {}}


def save_cursor(cursor: dict[str, Any]) -> None:
    CURSOR_FILE.parent.mkdir(parents=True, exist_ok=True)
    CURSOR_FILE.write_text(json.dumps(cursor, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def collect_workspace_changes(since_ts: float) -> list[dict[str, Any]]:
    changes: list[dict[str, Any]] = []
    for rel_dir in WATCH_DIRS:
        base = WORKSPACE_ROOT / rel_dir
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if not path.is_file():
                continue
            if path.suffix.lower() not in WATCH_EXTS:
                continue
            if path.name in IGNORED_FILES:
                continue
            mtime = path.stat().st_mtime
            if mtime >= since_ts:
                changes.append(
                    {
                        "path": path.relative_to(WORKSPACE_ROOT).as_posix(),
                        "modified_utc": dt.datetime.fromtimestamp(mtime, dt.timezone.utc).strftime(
                            "%Y-%m-%d %H:%M UTC"
                        ),
                        "size_bytes": path.stat().st_size,
                    }
                )
    changes.sort(key=lambda item: item["modified_utc"], reverse=True)
    return changes


def query_conversation_service() -> list[dict[str, Any]] | None:
    ls_addr = os.environ.get("ANTIGRAVITY_LS_ADDRESS", "").strip()
    csrf = os.environ.get("ANTIGRAVITY_CSRF_TOKEN", "").strip()
    project_id = os.environ.get("ANTIGRAVITY_PROJECT_ID", "").strip()
    if not ls_addr or not csrf:
        return None

    url = f"http://{ls_addr}/product.v1.ConversationService/ListConversations"
    payload: dict[str, Any] = {"pageSize": 30, "includeArchived": False}
    if project_id:
        payload["projectId"] = project_id

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Connect-Protocol-Version": "1",
            "x-antigravity-csrf-token": csrf,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data.get("conversations", [])
    except (urllib.error.URLError, TimeoutError, ValueError, OSError):
        return None


def find_brain_dir() -> pathlib.Path | None:
    home = pathlib.Path.home()
    candidate = home / ".gemini" / "antigravity" / "brain"
    return candidate if candidate.exists() else None


def extract_transcript_delta(
    transcript_path: pathlib.Path,
    start_line: int,
    workspace_hint: str,
) -> tuple[bool, int, list[str], list[str]]:
    """
    Lê apenas as linhas novas de um transcript.jsonl.
    Retorna (pertence_ao_workspace, total_linhas, pedidos_usuario, respostas_resumidas).
    """
    if not transcript_path.exists():
        return False, start_line, [], []

    belongs = False
    user_msgs: list[str] = []
    assistant_msgs: list[str] = []
    total_lines = 0
    ws_lower = workspace_hint.lower()

    try:
        with transcript_path.open("r", encoding="utf-8", errors="ignore") as fh:
            for idx, raw_line in enumerate(fh, start=1):
                total_lines = idx
                if not belongs and ws_lower in raw_line.lower():
                    belongs = True
                if idx <= start_line:
                    continue
                try:
                    entry = json.loads(raw_line)
                except ValueError:
                    continue
                role = str(entry.get("role") or "").lower()
                etype = str(entry.get("type") or "").upper()
                text = ""
                if etype == "USER_INPUT" or "user" in role:
                    raw_t = entry.get("content") or entry.get("text") or entry.get("message") or ""
                    if isinstance(raw_t, str):
                        text = raw_t
                elif etype == "PLANNER_RESPONSE" or "model" in role or "assistant" in role:
                    raw_t = entry.get("response") or entry.get("content") or entry.get("text") or ""
                    if isinstance(raw_t, str):
                        text = raw_t
                text = re.sub(r"<ADDITIONAL_METADATA>.*?</ADDITIONAL_METADATA>", "", text, flags=re.S)
                text = re.sub(r"</?USER_REQUEST>", "", text)
                text = " ".join(text.split())
                if not text:
                    continue
                if etype == "USER_INPUT" or "user" in role:
                    user_msgs.append(text[:220])
                else:
                    assistant_msgs.append(text[:240])
    except OSError:
        return False, start_line, [], []

    return belongs, total_lines, user_msgs[-5:], assistant_msgs[-3:]


def collect_antigravity_chats(
    since_ts: float,
    seen_lines: dict[str, int],
) -> tuple[str, list[dict[str, Any]], dict[str, int]]:
    current_id = os.environ.get("ANTIGRAVITY_CONVERSATION_ID", "").strip()
    brain_dir = find_brain_dir()
    new_seen = dict(seen_lines)
    results: list[dict[str, Any]] = []

    conversations = query_conversation_service()
    mode = "ConversationService + transcript.jsonl" if conversations is not None else "Fallback local transcript.jsonl"

    if conversations is not None:
        for conv in conversations:
            cid = conv.get("id", "")
            if not cid or cid == current_id:
                continue
            meta = conv.get("metadata", {}) or {}
            if meta.get("parentConversationId"):
                continue  # ignora subagentes
            ann = conv.get("annotations", {}) or {}
            state = conv.get("state", {}) or {}
            title = ann.get("title") or state.get("summary") or cid[:8]
            update_time = state.get("updateTime", "")

            transcript = (
                brain_dir / cid / ".system_generated" / "logs" / "transcript.jsonl"
                if brain_dir
                else pathlib.Path()
            )
            prev_line = int(seen_lines.get(cid, 0))
            _, total_lines, u_msgs, a_msgs = extract_transcript_delta(
                transcript, prev_line, WORKSPACE_ROOT.name
            )
            new_seen[cid] = total_lines
            if total_lines > prev_line or u_msgs:
                results.append(
                    {
                        "conversation_id": cid,
                        "title": title,
                        "update_time": update_time,
                        "new_lines": max(0, total_lines - prev_line),
                        "recent_user_prompts": u_msgs,
                        "recent_assistant_snippets": a_msgs,
                    }
                )
    elif brain_dir is not None:
        for conv_dir in brain_dir.iterdir():
            if not conv_dir.is_dir():
                continue
            cid = conv_dir.name
            if cid == current_id:
                continue
            transcript = conv_dir / ".system_generated" / "logs" / "transcript.jsonl"
            if not transcript.exists():
                continue
            if transcript.stat().st_mtime < since_ts:
                continue
            prev_line = int(seen_lines.get(cid, 0))
            belongs, total_lines, u_msgs, a_msgs = extract_transcript_delta(
                transcript, prev_line, WORKSPACE_ROOT.name
            )
            if not belongs:
                continue
            new_seen[cid] = total_lines
            if total_lines > prev_line:
                results.append(
                    {
                        "conversation_id": cid,
                        "title": f"Chat {cid[:8]}",
                        "update_time": dt.datetime.fromtimestamp(
                            transcript.stat().st_mtime, dt.timezone.utc
                        ).strftime("%Y-%m-%d %H:%M UTC"),
                        "new_lines": total_lines - prev_line,
                        "recent_user_prompts": u_msgs,
                        "recent_assistant_snippets": a_msgs,
                    }
                )

    results.sort(key=lambda item: item.get("update_time", ""), reverse=True)
    return mode, results[:15], new_seen


def main() -> int:
    parser = argparse.ArgumentParser(description="Coletor de delta das Estações (Estação 0).")
    parser.add_argument("--hours", type=int, default=48, help="Janela fallback em horas caso não haja cursor.")
    parser.add_argument("--commit-cursor", action="store_true", help="Atualiza docs/.sync_cursor.json.")
    parser.add_argument("--json", action="store_true", help="Saída em JSON estruturado.")
    args = parser.parse_args()

    cursor = load_cursor(args.hours)
    if args.hours != 48 and not args.commit_cursor:
        since_dt = utc_now() - dt.timedelta(hours=args.hours)
    else:
        try:
            since_dt = dt.datetime.fromisoformat(cursor["last_sync_utc"])
        except Exception:
            since_dt = utc_now() - dt.timedelta(hours=args.hours)

    since_ts = since_dt.timestamp()
    ws_changes = collect_workspace_changes(since_ts)
    chat_mode, chat_deltas, new_seen = collect_antigravity_chats(
        since_ts, cursor.get("seen_transcript_lines", {})
    )

    report = {
        "generated_utc": utc_now().strftime("%Y-%m-%d %H:%M UTC"),
        "since_utc": since_dt.strftime("%Y-%m-%d %H:%M UTC"),
        "workspace_files_changed": ws_changes,
        "chat_scan_mode": chat_mode,
        "sibling_chats_delta": chat_deltas,
    }

    if args.commit_cursor:
        save_cursor(
            {
                "last_sync_utc": utc_now().isoformat(),
                "seen_transcript_lines": new_seen,
            }
        )

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0

    print(f"=== RELATÓRIO DELTA — ESTAÇÃO 0 ({report['generated_utc']}) ===")
    print(f"Janela desde: {report['since_utc']}")
    print(f"\n[1] ARQUIVOS MODIFICADOS NO WORKSPACE ({len(ws_changes)}):")
    for item in ws_changes[:25]:
        print(f"  - {item['path']} ({item['modified_utc']})")
    if len(ws_changes) > 25:
        print(f"  ... e mais {len(ws_changes) - 25} arquivos.")

    print(f"\n[2] CHATS IRMÃOS ({chat_mode}) — {len(chat_deltas)} com delta:")
    for chat in chat_deltas:
        print(f"  * [{chat['conversation_id'][:8]}] {chat['title']} (+{chat['new_lines']} linhas | {chat['update_time']})")
        for p in chat["recent_user_prompts"][-2:]:
            print(f"      USER: {p}")
        for a in chat["recent_assistant_snippets"][-1:]:
            print(f"      AGENTE: {a}")

    if args.commit_cursor:
        print(f"\n[OK] Cursor atualizado em {CURSOR_FILE.relative_to(WORKSPACE_ROOT).as_posix()}.")
    else:
        print("\n[INFO] Modo somente leitura. Use --commit-cursor após consolidar em docs/APRENDIZADOS.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
