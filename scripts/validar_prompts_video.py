#!/usr/bin/env python3
"""
Validador Automático de Prompts de Vídeo & Narração (Estação 1 — Esteira de Produção Audiovisual).
Uso:
  python scripts/validar_prompts_video.py --prompt "..."
  python scripts/validar_prompts_video.py --arquivo <storyboard.md>
  python scripts/validar_prompts_video.py --fala "texto em PT-BR"

Bloqueia automaticamente os erros recorrentes documentados em docs/APRENDIZADOS.md:
1. Re-descrição de cenário/objetos no corpo do prompt (induz morphing no Gemini Web).
2. Meta-instruções de contagem ou negações de fala/objeto no corpo (induz eco/pop-in).
3. Homógrafos e armadilhas de pronúncia PT-BR (força, dobro, cânions, sede, jogo, acordo).
4. Falas longas (>12 palavras) ou 2 orações quebradas com '?!' (induz gagueira/repetição).
"""
import argparse
import re
import sys
from pathlib import Path

FRASE_LOCK_OBRIGATORIA = "Animate the EXACT attached start frame on a locked-off static tripod camera"
FRASE_BG_OBRIGATORIA = "Keep 100% of the background, lighting, sky, and stationary objects unchanged from the attached image."

TERMOS_CENARIO_CORPO = [
    r"\bcanyon\b", r"\bcanyons\b", r"\bcliffs?\b", r"\bpalms?\b",
    r"\bsunset\b", r"\bsunrise\b", r"\bsilhouettes?\b", r"\bstream reflection\b",
    r"\bwooden table\b", r"\bmetal crates?\b", r"\bcrates?\b", r"\bstakes\b",
    r"\bbriefcase\b", r"\bsunlight rays?\b", r"\bfallen fruits?\b", r"\bseedlings?\b",
    r"\bmountain\b", r"\bwaterfall\b", r"\bclearing\b", r"\bforest\b",
    r"\briver\b", r"\bbeach\b", r"\bocean\b", r"\bskyline\b",
]

TERMOS_PROIBIDOS_CORPO = [
    (r"\bspeaks?\s+once\b", "Meta-instrução 'speaks once' ativa loop de repetição de áudio."),
    (r"\bspeaking\s+twice\b|\brepeating\s+words?\b", "Negação de repetição ativa loop de repetição no modelo."),
    (r"\bdoes\s+not\s+talk\b|\bnot\s+speaking\b|\bnever\s+speaks?\b", "Negação de fala perto do ouvinte induz boca trocada — use estado positivo ('lips firmly closed')."),
    (r"\bzero\s+people\b|\bno\s+people\b|\bnever\s+floating\b|\bnot\s+floating\b", "Negação visual no corpo do prompt induz morphing/pop-in — mova restrições curtas apenas para 'Exclude:'."),
    (r"\bjump\s+cut\b|\bmatch\s+cut\b|\[\d{2}:\d{2}", "Timestamps/cortes conflitam com Tela Segura e quebram lip-sync em 8–10s."),
]

HOMOGRAFOS_PTBR = {
    "força": "Homógrafo PT-BR (fôrça substantivo vs. fórça verbo) — use 'o poder', 'a coragem' ou 'a alegria'.",
    "dobro": "Homógrafo PT-BR (dôbro vs. dóbro) — use 'duas vezes mais'.",
    "cânions": "Pronúncia anglicizada no Gemini TTS — use 'paredões' ou 'vales rochosos'.",
    "cânion": "Pronúncia anglicizada no Gemini TTS — use 'paredão' ou 'vale rochoso'.",
    "sede": "Homógrafo PT-BR (sêde vs. séde) — substitua por sinônimo inequívoco.",
    "jogo": "Homógrafo PT-BR (jôgo vs. jógo) — substitua por 'brincadeira' ou 'partida'.",
    "acordo": "Homógrafo PT-BR (acôrdo vs. acórdo) — substitua por 'combinado' ou 'pacto'.",
}


def validar_fala_ptbr(fala: str, contexto: str = "Fala") -> tuple[list[str], list[str]]:
    erros, avisos = [], []
    fala_clean = fala.strip()
    palavras = re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9-]+", fala_clean)
    if len(palavras) > 12:
        avisos.append(f"[{contexto}] {len(palavras)} palavras (>12): risco aumentado de gagueira/corte. Encurte para 8–11 palavras.")
    if "?!" in fala_clean or (fala_clean.count("!") + fala_clean.count("?") >= 2 and len(palavras) >= 10):
        avisos.append(f"[{contexto}] Duas orações exclamativas/interrogativas ('?!' ou 2 pontuações) aumentam risco de repetição de palavra no Gemini Web. Prefira 1 oração fluida.")
    lower = fala_clean.lower()
    for termo, motivo in HOMOGRAFOS_PTBR.items():
        if re.search(rf"\b{re.escape(termo)}\b", lower):
            erros.append(f"[{contexto}] Termo bloqueado '{termo}': {motivo}")
    # Palavras quase gêmeas (ex.: tudo / todos)
    if re.search(r"\btudo\b", lower) and re.search(r"\btodos\b", lower):
        erros.append(f"[{contexto}] Par quase gêmeo 'tudo' + 'todos' na mesma frase causa eco no Gemini Web.")
    return erros, avisos


def validar_prompt_video(prompt: str, nome: str = "Prompt") -> tuple[list[str], list[str]]:
    erros, avisos = [], []
    p = prompt.strip()
    if not p.startswith(FRASE_LOCK_OBRIGATORIA):
        erros.append(f"[{nome}] Não abre com trava anti-morphing obrigatória: '{FRASE_LOCK_OBRIGATORIA}'.")
    if FRASE_BG_OBRIGATORIA not in p:
        erros.append(f"[{nome}] Falta a frase genérica obrigatória de fundo travado: '{FRASE_BG_OBRIGATORIA}'.")

    # Separa corpo antes de 'Exclude:' e sem o trecho da fala PT-BR entre aspas
    corpo = p.split("Exclude:")[0]
    falas = re.findall(r'"([^"]+)"', corpo)
    corpo_sem_fala = re.sub(r'"[^"]+"', '""', corpo)
    # Remove a parte de Audio: ao checar termos de cenário
    corpo_visual = corpo_sem_fala.split("Audio:")[0]

    for pat in TERMOS_CENARIO_CORPO:
        m = re.search(pat, corpo_visual, flags=re.IGNORECASE)
        if m:
            erros.append(
                f"[{nome}] Re-descrição de cenário/objeto no corpo visual ('{m.group(0)}'). "
                "Remova para evitar morphing no Gemini Web (APRENDIZADOS.md L.24)."
            )

    for pat, motivo in TERMOS_PROIBIDOS_CORPO:
        if re.search(pat, corpo_sem_fala, flags=re.IGNORECASE):
            erros.append(f"[{nome}] {motivo}")

    if "Exclude:" not in p:
        erros.append(f"[{nome}] Falta cláusula 'Exclude:' no final do prompt.")
    if "no background music" not in p.lower():
        avisos.append(f"[{nome}] Faltou 'no background music' em Audio:.")

    if not falas:
        avisos.append(f"[{nome}] Nenhuma fala PT-BR entre aspas encontrada.")
    for f in falas:
        fe, fa = validar_fala_ptbr(f, f"{nome}/Diálogo")
        erros.extend(fe)
        avisos.extend(fa)
    return erros, avisos


def main() -> int:
    ap = argparse.ArgumentParser(description="Validador automático de prompts de vídeo e narrações.")
    ap.add_argument("--prompt", help="Prompt único de vídeo para validar.")
    ap.add_argument("--stdin", action="store_true", help="Lê prompt único via stdin (evita problemas de aspas no PowerShell).")
    ap.add_argument("--fala", help="Texto único de narração/diálogo PT-BR para validar.")
    ap.add_argument("--arquivo", help="Arquivo markdown de storyboard para varrer prompts de vídeo e falas.")
    args = ap.parse_args()

    erros_tot, avisos_tot = [], []
    if args.stdin:
        args.prompt = sys.stdin.read().strip()
    if args.prompt:
        e, a = validar_prompt_video(args.prompt, "CLI")
        erros_tot.extend(e)
        avisos_tot.extend(a)
    if args.fala:
        e, a = validar_fala_ptbr(args.fala, "Fala")
        erros_tot.extend(e)
        avisos_tot.extend(a)
    if args.arquivo:
        txt = Path(args.arquivo).read_text(encoding="utf-8")
        for idx, m in enumerate(re.finditer(r"`(Animate the EXACT[^`]+)`", txt), 1):
            e, a = validar_prompt_video(m.group(1), f"Cena#{idx:02d}")
            erros_tot.extend(e)
            avisos_tot.extend(a)
        for idx, m in enumerate(re.finditer(r'>\s*\*"([^"]+)"\*', txt), 1):
            e, a = validar_fala_ptbr(m.group(1), f"Off/Fala#{idx:02d}")
            erros_tot.extend(e)
            avisos_tot.extend(a)

    for a in avisos_tot:
        print(f"AVISO: {a}")
    for e in erros_tot:
        print(f"ERRO:  {e}")

    print(f"RESUMO: {len(erros_tot)} erro(s) bloqueante(s) | {len(avisos_tot)} aviso(s).")
    return 1 if erros_tot else 0


if __name__ == "__main__":
    sys.exit(main())
