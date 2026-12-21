#!/usr/bin/env python3
"""
publicar_motor.py — Exportador por Lista Branca + Scanner Anti-Vazamento (DLP)
para sincronizar o Motor Agnóstico da Agência no repositório GitHub configurado.

Regra de Segurança:
- NUNCA copia config/studio.json, chaves.env, tokens OAuth, chaves SSH, episódios ou dados de negócio.
- Copia apenas a Lista Branca explícita do Motor.
- Executa Scanner DLP em TODOS os arquivos do staging antes de liberar commit ou push.

Uso:
  python scripts/publicar_motor.py --dry-run
  python scripts/publicar_motor.py --stage
  python scripts/publicar_motor.py --push --message "feat: arquitetura Estação 0-4"
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import shutil
import subprocess
import sys
from typing import Any

WORKSPACE_ROOT = pathlib.Path(__file__).resolve().parent.parent
STUDIO_CONFIG_PATH = WORKSPACE_ROOT / "config" / "studio.json"
GLOBAL_NOVEL_SKILL_DIR = pathlib.Path.home() / ".gemini" / "config" / "skills" / "novel-series-studio"

# Lista Branca estrita de skills da Agência que vão para o repositório do Motor
ENGINE_SKILLS = [
    "orquestrador",
    "sincronizar-chats",
    "revisao-externa",
    "cardapio",
    "publicar-esteira",
    "status-producao",
    "nova-saga",
    "novo-episodio",
    "produzir-ep",
    "status-site",
    "site-deploy",
    "status-rotina",
    "distribuir",
    "status-negocios",
    "monetizar",
]

# Arquivos individuais da Lista Branca (origem relativa -> destino relativo no repo Motor)
ENGINE_FILES = {
    "config/studio.example.json": "config/studio.example.json",
    "docs/cardapio_skills.json": "docs/cardapio_skills.json",
    "docs/arquitetura_agencia.html": "docs/arquitetura_agencia.html",
    "scripts/coletar_chats.py": "scripts/coletar_chats.py",
    "scripts/publicar_motor.py": "scripts/publicar_motor.py",
}

# Padrões regex de credenciais que bloqueiam 100% qualquer exportação
SECRET_PATTERNS = [
    ("Google API Key", re.compile(r"(?<![A-Za-z0-9+/=])AIza[0-9A-Za-z\-_]{35}(?![A-Za-z0-9+/=])")),
    ("GitHub Token", re.compile(r"(?<![A-Za-z0-9_])(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}")),
    ("OpenAI / Anthropic Key", re.compile(r"(?<![A-Za-z0-9_\-])sk-[A-Za-z0-9\-_]{24,}")),
    ("Meta Access Token", re.compile(r"(?<![A-Za-z0-9+/=])EAA[A-Za-z0-9]{50,}(?![A-Za-z0-9+/=])")),
    ("Private Key PEM", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("Generic Password Assignment", re.compile(r"(?i)(password|passwd|secret_key|client_secret)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]")),
]

TEXT_EXTS = {".md", ".json", ".py", ".tsv", ".txt", ".html", ".yml", ".yaml", ".sh", ".ps1", ".gitignore"}


def load_studio_config() -> dict[str, Any]:
    if not STUDIO_CONFIG_PATH.exists():
        raise FileNotFoundError(f"Arquivo ausente: {STUDIO_CONFIG_PATH}")
    return json.loads(STUDIO_CONFIG_PATH.read_text(encoding="utf-8"))


def run_git(repo_dir: pathlib.Path, args: list[str], check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(repo_dir), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=check,
    )


def ensure_staging_repo(staging_dir: pathlib.Path, remote_url: str) -> None:
    if not staging_dir.exists():
        staging_dir.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", remote_url, str(staging_dir)], check=True)
    elif not (staging_dir / ".git").exists():
        raise RuntimeError(f"{staging_dir} existe mas não é um repositório Git.")


def copy_file(src: pathlib.Path, dst: pathlib.Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def sync_dir_clean(src: pathlib.Path, dst: pathlib.Path, ignore_names: set[str] | None = None) -> None:
    ignore_names = ignore_names or set()
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True, exist_ok=True)
    for item in src.rglob("*"):
        if any(part in ignore_names for part in item.parts):
            continue
        rel = item.relative_to(src)
        target = dst / rel
        if item.is_dir():
            target.mkdir(parents=True, exist_ok=True)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target)


def generate_template_files(staging_dir: pathlib.Path) -> None:
    """Gera arquivos agnósticos do Motor (AGENTS.md, README.md, .gitignore, docs/templates/*)."""
    gitignore_content = """# Configuração local e segredos (NUNCA versionar)
config/studio.json
chaves.env
.env
.env.*
youtube_client_secret.json
youtube_token.json
*.pem
*.key
id_ed25519*
docs/.sync_cursor.json

# Artefatos locais e caches
__pycache__/
*.pyc
.DS_Store
Thumbs.db
graphify-out/
"""
    (staging_dir / ".gitignore").write_text(gitignore_content, encoding="utf-8")

    agents_engine = """# AGENTS.md — Arquitetura Operacional da Agência Multi-Agente (Estações 0 a 4)

> **Leia este arquivo no início de qualquer conversa neste repositório.**
> Todos os parâmetros específicos do seu estúdio (domínio, canais, VPS, pastas) residem em `config/studio.json` (copiado de `config/studio.example.json` e **nunca versionado**).

---

## 1. Arquitetura de Isolamento por Estações
- Execute cada departamento em **conversa limpa e dedicada**. Não misture governança, produção audiovisual, engenharia web, distribuição social e monetização na mesma janela de contexto.
- Leia primeiro o índice fino `docs/MAPA_CEREBRO.md` (`< 120` linhas) e abra arquivos profundos apenas sob demanda.
- **Contrato de Passagem de Bastão & Single-Writer:** registre toda passagem de bastão em `docs/handoffs.jsonl`, valide contratos via `scripts/validar_estado.py` e respeite o dono único por arquivo (`estado.json` / `LEDGER_PRODUCAO.tsv` = Estação 1; `site/*` = Estação 2; `lancamento/*` = Estação 3; `estrategia/MONETIZACAO.md` = Estação 4).

---

## 2. Mapa das 5 Estações

| Estação | Escopo Exclusivo | Comandos `/` | Entradas Principais | Saídas |
| :--- | :--- | :--- | :--- | :--- |
| **Estação 0 — Orquestrador** | Governança, sincronização de chats, Segundo Cérebro, validação cross-model, cardápio de skills, arquitetura e publicação do Motor | `/orquestrador`, `/sincronizar-chats`, `/revisao-externa`, `/cardapio`, `/publicar-esteira` | `docs/MAPA_CEREBRO.md`, `config/studio.json`, `docs/DECISOES_ADR.md`, `estrategia/EXPERIMENTOS.tsv` | Painel executivo, aprendizados consolidados, ADRs, mapa Archify e releases seguros no GitHub |
| **Estação 1 — Produção Audiovisual** | Ideação (`grill-me`), Bíblia, Storyboard, Keyframes 3D, TTS, Vídeo 3D (Gemini Web Neon Alto / Flow fallback), Montagem sub-pixel, Embalagem lossless, QA Agentic, Teasers `9:16` e Thumbnails | `/status-producao`, `/nova-saga`, `/novo-episodio`, `/produzir-ep`, `/cardapio` | `config/studio.json`, `docs/MARCA.md`, Bíblia da Saga, `estado.json` | Episódio `16:9`, Teasers/Reels `9:16`, Thumbnails, `.srt`, `LEDGER_PRODUCAO.tsv` e `estado.json` |
| **Estação 2 — Engenharia Web & Infra** | Site oficial, design anti-slop, SEO técnico, performance, acessibilidade, Git e deploy isolado na VPS | `/status-site`, `/site-deploy`, `/cardapio` | `config/studio.json`, `site/DESIGN.md`, `docs/CATALOGO.md` | Código versionado e publicado em produção com rollback seguro |
| **Estação 3 — Distribuição & Redes** | SEO de canais, publicação/agendamento YouTube e Instagram, cron na VPS, rotina YouTube Studio e coleta diária de métricas | `/status-rotina`, `/distribuir`, `/cardapio` | `config/studio.json`, `docs/CATALOGO.md`, `lancamento/` | Publicações agendadas, métricas diárias e `docs/CATALOGO.md` atualizado |
| **Estação 4 — Negócios & Monetização** | Escada de receita em 5 camadas, análise de métricas e experimentos comerciais éticos | `/status-negocios`, `/monetizar`, `/cardapio` | `config/studio.json`, `docs/CATALOGO.md`, `lancamento/metricas_diarias.csv`, `estrategia/EXPERIMENTOS.tsv` | Planos em `estrategia/` e passagens de bastão |

---

## 3. Guardrails Invioláveis
1. **Segurança & Zero Vazamento:** nunca armazene senhas/tokens em `config/studio.json` nem exiba/versione arquivos de segredo (`chaves.env`, tokens OAuth, chaves SSH).
2. **Soberania da Bíblia:** não altere vozes, nomes ou designs travados na Bíblia da Saga sem aprovação prévia.
3. **Auditoria Pré-Entrega:** valide artefatos visuais, audiovisuais e web antes de entregar.
4. **Registro de Aprendizado:** registre toda correção recorrente em `docs/APRENDIZADOS.md` imediatamente.
5. **Cardápio Sob Demanda:** consulte `/cardapio` em qualquer Estação para ativar skills opcionais sem poluir o contexto.
"""
    (staging_dir / "AGENTS.md").write_text(agents_engine, encoding="utf-8")

    templates_dir = staging_dir / "docs" / "templates"
    templates_dir.mkdir(parents=True, exist_ok=True)

    (templates_dir / "MARCA.template.md").write_text(
        "# MARCA.md — DNA Oficial do Estúdio\n\n"
        "## 1. Identidade\n- **Nome:**\n- **Tagline:**\n- **Público-alvo:**\n- **Padrão Editorial:**\n\n"
        "## 2. Paleta & Tipografia\n- **Cores principais:**\n- **Fontes:**\n\n"
        "## 3. Pilares Editoriais\n1. ...\n",
        encoding="utf-8",
    )
    (templates_dir / "CATALOGO.template.md").write_text(
        "# CATALOGO.md — Painel Vivo de Sagas & Episódios\n\n"
        "| Ep. | Título | Status | Link Episódio (16:9) | Link Teaser (9:16) |\n"
        "| :---: | :--- | :--- | :--- | :--- |\n"
        "| **01** | Exemplo | Planejado | — | — |\n",
        encoding="utf-8",
    )
    (templates_dir / "APRENDIZADOS.template.md").write_text(
        "# APRENDIZADOS.md — Caderno de Aprendizado Vivo\n\n"
        "> Toda correção recorrente entra aqui para nenhum agente repetir o mesmo erro.\n\n"
        "## 1. Produção\n- ...\n\n## 2. Web & Infra\n- ...\n\n## 3. Distribuição\n- ...\n\n## 4. Negócios\n- ...\n",
        encoding="utf-8",
    )
    (templates_dir / "DECISOES_ADR.template.md").write_text(
        "# DECISOES_ADR.md — Registro de Decisões Arquiteturais\n\n"
        "## ADR-001 — Exemplo\n- **Data:** YYYY-MM-DD\n- **Status:** `ACEITO`\n"
        "- **Contexto:** ...\n- **Decisão:** ...\n- **Trade-off:** ...\n",
        encoding="utf-8",
    )
    (templates_dir / "MAPA_CEREBRO.template.md").write_text(
        "# MAPA_CEREBRO.md — Índice Fino (< 120 linhas)\n\n"
        "- `AGENTS.md` — Mapa das 5 Estações\n"
        "- `config/studio.json` — Configuração operacional local (gitignored)\n"
        "- `docs/MARCA.md` — Identidade da marca\n"
        "- `docs/CATALOGO.md` — Inventário de produção\n"
        "- `docs/APRENDIZADOS.md` — Regras técnicas consolidadas\n"
        "- `docs/DECISOES_ADR.md` — Decisões arquiteturais\n"
        "- `estrategia/EXPERIMENTOS.tsv` — Experimentos controlados\n",
        encoding="utf-8",
    )
    (templates_dir / "EXPERIMENTOS.template.tsv").write_text(
        "id\tdata\testacao\thipotese\tmetrica_alvo\tbaseline\tresultado\tveredito\tnotas\n",
        encoding="utf-8",
    )
    (templates_dir / "LEDGER_PRODUCAO.template.tsv").write_text(
        "episodio\tdata_conclusao\thoras_humanas\tcreditos_geracao\trefacoes_imagens\trefacoes_clipes\terros_qa_final\tduracao_s\tnotas\n",
        encoding="utf-8",
    )
    (templates_dir / "handoffs.template.jsonl").write_text(
        '{"id": "HO-001", "ts": "2026-01-01T00:00:00-03:00", "from": "estacao-0", "to": "estacao-1", "priority": "MEDIA", "status": "PENDENTE", "title": "Exemplo de passagem de bastao", "details": "Descreva a entrega esperada e os arquivos de referencia.", "refs": ["docs/CATALOGO.md"]}\n',
        encoding="utf-8",
    )
    (templates_dir / "estado_episodio.template.json").write_text(
        json.dumps(
            {
                "saga": "Nome da Saga",
                "episodio": "01",
                "titulo": "Título do Episódio",
                "etapas": {
                    "01_ideacao_grill": {"status": "pendente"},
                    "02_biblia_e_storyboard": {"status": "pendente"},
                    "03_keyframes_3d": {"status": "pendente"},
                    "04_audios_tts": {"status": "pendente"},
                    "05_gate2_midia_base": {"status": "pendente"},
                    "06_clipes_flow": {"status": "pendente"},
                    "07_montagem_e_embalagem": {"status": "pendente"},
                    "08_auditoria_dupla_gate3": {"status": "pendente"},
                    "09_teaser_9x16": {"status": "pendente"},
                },
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )

    readme = """# EsteiraVideo — Agência de Conteúdo Multi-Agente (Estações 0 a 4)

Arquitetura reutilizável para operar uma agência completa de criação de conteúdo animado 3D, web, distribuição multicanal e monetização usando agentes especializados em janelas de contexto isoladas.

## Arquitetura da Agência

```mermaid
flowchart TD
    E0["Estação 0 — Agente Orquestrador<br/>/orquestrador • /sincronizar-chats • /revisao-externa • /publicar-esteira"]
    C["/cardapio — Catálogo Dinâmico de Skills<br/>docs/cardapio_skills.json"]
    B["Segundo Cérebro (3 Camadas)<br/>MAPA_CEREBRO.md • APRENDIZADOS.md • DECISOES_ADR.md • EXPERIMENTOS.tsv • Graphify"]

    E1["Estação 1 — Produção Audiovisual<br/>/nova-saga • /novo-episodio • /produzir-ep • /status-producao"]
    E2["Estação 2 — Engenharia Web & Infra<br/>/status-site • /site-deploy"]
    E3["Estação 3 — Distribuição & Redes<br/>/status-rotina • /distribuir"]
    E4["Estação 4 — Negócios & Monetização<br/>/status-negocios • /monetizar"]

    E0 <--> B
    E0 --> C
    E0 --> E1 & E2 & E3 & E4
    E1 -->|Episódio 16:9 + Teasers 9:16 + Thumb| E3
    E3 -->|Links públicos no CATALOGO.md| E2
    E3 -->|Métricas diárias + Comparativo| E4
    E4 -->|Especificações de produtos/CTAs| E1 & E2 & E3
```

> **Mapa Interativo Detalhado (Archify):** abra `docs/arquitetura_agencia.html` no navegador para explorar nós, camadas, artefatos e jornada ponta a ponta com zoom, busca e rastreamento de conexões.

## Comece em 10 Minutos (Monte sua Própria Instância)

1. Clone este repositório no seu workspace.
2. Copie `config/studio.example.json` para `config/studio.json` (já está no `.gitignore`) e preencha os parâmetros do seu estúdio.
   - **Segurança:** nunca coloque senhas, API keys ou tokens em `config/studio.json`. Mantenha credenciais em arquivos locais gitignored (`chaves.env`, tokens OAuth, chave SSH).
3. Copie os templates de `docs/templates/` para `docs/` e `estrategia/`.
4. Instale a skill global de produção 3D copiando `skills-globais/novel-series-studio/` para o diretório de skills globais do seu agente.
5. Abra um chat dedicado por Estação e execute `/orquestrador` ou `/cardapio`.

## Segurança & Exportação Limpa
- `scripts/publicar_motor.py` exporta apenas arquivos da Lista Branca e bloqueia automaticamente qualquer vazamento de segredos ou dados privados via Scanner DLP.
"""
    (staging_dir / "README.md").write_text(readme, encoding="utf-8")


def run_dlp_scanner(staging_dir: pathlib.Path, forbidden_terms: list[str]) -> list[str]:
    alerts: list[str] = []
    # 1. Bloquear arquivos proibidos por nome
    forbidden_filenames = {"studio.json", "chaves.env", "youtube_client_secret.json", "youtube_token.json"}
    for path in staging_dir.rglob("*"):
        if ".git" in path.parts:
            continue
        if path.is_file() and path.name in forbidden_filenames:
            alerts.append(f"[ARQUIVO PROIBIDO] {path.relative_to(staging_dir).as_posix()}")
            continue
        if not path.is_file() or path.suffix.lower() not in TEXT_EXTS:
            continue
        try:
            content = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        rel = path.relative_to(staging_dir).as_posix()
        for line_no, line in enumerate(content.splitlines(), start=1):
            for label, regex in SECRET_PATTERNS:
                if regex.search(line):
                    alerts.append(f"[SEGREDO:{label}] {rel}:{line_no}")
            for term in forbidden_terms:
                if term and term.lower() in line.lower():
                    alerts.append(f"[TERMO PRIVADO:'{term}'] {rel}:{line_no}")
    return alerts


def stage_motor(config: dict[str, Any], staging_dir: pathlib.Path) -> list[str]:
    # Limpa diretórios gerenciados no staging (preserva .git)
    for managed in [".agents", "config", "docs", "scripts", "skills-globais"]:
        target = staging_dir / managed
        if target.exists():
            shutil.rmtree(target)

    # Remove arquivos antigos da raiz caso estivessem soltos antes da reorganização para skills-globais/
    for legacy_root in ["SKILL.md", "references"]:
        legacy_path = staging_dir / legacy_root
        if legacy_path.is_dir():
            shutil.rmtree(legacy_path)
        elif legacy_path.is_file():
            legacy_path.unlink()

    # 1. Copiar skills da Lista Branca
    for skill in ENGINE_SKILLS:
        src = WORKSPACE_ROOT / ".agents" / "skills" / skill
        if not src.exists():
            raise FileNotFoundError(f"Skill da lista branca ausente: {src}")
        sync_dir_clean(src, staging_dir / ".agents" / "skills" / skill, ignore_names={"__pycache__"})

    # 2. Copiar arquivos individuais da Lista Branca
    for src_rel, dst_rel in ENGINE_FILES.items():
        src = WORKSPACE_ROOT / src_rel
        if src.exists():
            copy_file(src, staging_dir / dst_rel)

    # 3. Sincronizar skill global novel-series-studio (sem .git interno)
    if GLOBAL_NOVEL_SKILL_DIR.exists():
        sync_dir_clean(
            GLOBAL_NOVEL_SKILL_DIR,
            staging_dir / "skills-globais" / "novel-series-studio",
            ignore_names={".git", "__pycache__"},
        )

    # 4. Gerar templates, AGENTS.md, README.md e .gitignore agnósticos
    generate_template_files(staging_dir)

    # 5. Rodar Scanner DLP obrigatório
    forbidden_terms = config.get("engine_repo", {}).get("dlp_forbidden_terms", [])
    return run_dlp_scanner(staging_dir, forbidden_terms)


def main() -> int:
    parser = argparse.ArgumentParser(description="Exportador seguro do Motor da Agência com Scanner DLP.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true", help="Prepara staging temporário e executa Scanner DLP sem tocar no Git remoto.")
    mode.add_argument("--stage", action="store_true", help="Sincroniza o clone local de staging, roda DLP e exibe git status/diff sem fazer commit.")
    mode.add_argument("--push", action="store_true", help="Sincroniza, valida DLP, faz commit e push (exige --message).")
    parser.add_argument("--message", default="", help="Mensagem de commit para --push.")
    args = parser.parse_args()

    config = load_studio_config()
    engine_cfg = config.get("engine_repo", {})
    remote_url = engine_cfg.get("remote_url", "")
    staging_str = engine_cfg.get("local_staging_dir", "")

    if not remote_url or not staging_str:
        print("[ERRO] Configure engine_repo.remote_url e engine_repo.local_staging_dir em config/studio.json.", file=sys.stderr)
        return 2

    staging_dir = pathlib.Path(staging_str)
    if args.dry_run:
        tmp_dir = WORKSPACE_ROOT / ".tmp_motor_dryrun"
        if tmp_dir.exists():
            shutil.rmtree(tmp_dir)
        tmp_dir.mkdir(parents=True)
        try:
            alerts = stage_motor(config, tmp_dir)
            file_count = sum(1 for p in tmp_dir.rglob("*") if p.is_file())
            print(f"[DRY-RUN] {file_count} arquivos preparados na Lista Branca.")
            if alerts:
                print(f"[BLOQUEADO — DLP] {len(alerts)} alerta(s) encontrado(s):")
                for a in alerts[:30]:
                    print(f"  - {a}")
                return 1
            print("[APROVADO — DLP] 0 vazamentos ou segredos detectados.")
            return 0
        finally:
            shutil.rmtree(tmp_dir, ignore_errors=True)

    ensure_staging_repo(staging_dir, remote_url)
    alerts = stage_motor(config, staging_dir)
    if alerts:
        print(f"[BLOQUEADO — DLP] {len(alerts)} alerta(s) encontrado(s). Operação abortada:")
        for a in alerts[:30]:
            print(f"  - {a}")
        return 1

    print("[APROVADO — DLP] 0 vazamentos detectados no staging.")
    status = run_git(staging_dir, ["status", "-sb"])
    print("\n--- git status -sb ---")
    print(status.stdout.strip())

    if args.stage:
        diff_stat = run_git(staging_dir, ["diff", "--stat"])
        if diff_stat.stdout.strip():
            print("\n--- git diff --stat ---")
            print(diff_stat.stdout.strip())
        print(f"\n[STAGING PRONTO] Revise em {staging_dir} e rode --push --message '...' após aprovação.")
        return 0

    if not args.message.strip():
        print("[ERRO] --push exige --message '<mensagem do commit>'.", file=sys.stderr)
        return 2

    run_git(staging_dir, ["add", "-A"])
    diff_cached = run_git(staging_dir, ["diff", "--cached", "--quiet"], check=False)
    if diff_cached.returncode == 0:
        print("[INFO] Nenhuma alteração pendente para commit.")
        return 0

    run_git(staging_dir, ["commit", "-m", args.message.strip()])
    run_git(staging_dir, ["push", "origin", "main"])
    rev = run_git(staging_dir, ["rev-parse", "--short", "HEAD"]).stdout.strip()
    print(f"[PUBLICADO] Commit {rev} enviado para {remote_url}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
