import argparse
import os
import subprocess
import sys
import time
from pathlib import Path
from google import genai

MODELO_PADRAO = "gemini-4-neon"
LIMITE_CLIPE_CURTO_S = 20.0
FPS_CLIPE_CURTO = 4.0


def carregar_chave_env(env_path: str | None = None) -> str:
    """Lê API_KEY_AI_STUDIO, GEMINI_API_KEY ou GOOGLE_API_KEY de chaves.env (CWD ou projeto) sem expor no console."""
    if os.environ.get("GEMINI_API_KEY"):
        return os.environ["GEMINI_API_KEY"]
    candidatos = [Path(env_path)] if env_path else [
        Path.cwd() / "chaves.env",
        Path(__file__).resolve().parent.parent / "chaves.env",
    ]
    for p in candidatos:
        if p.exists():
            for linha in p.read_text(encoding="utf-8").splitlines():
                linha = linha.strip()
                if not linha or linha.startswith("#") or "=" not in linha:
                    continue
                k, v = linha.split("=", 1)
                k = k.strip()
                v = v.strip().strip('"').strip("'")
                if k in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "API_KEY_AI_STUDIO") and v:
                    return v
    raise RuntimeError("Chave da Gemini API não encontrada em GEMINI_API_KEY ou chaves.env.")


def obter_duracao_video(caminho_video: str) -> float | None:
    """Obtém a duração do vídeo em segundos via ffprobe (retorna None se falhar)."""
    try:
        out = subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                caminho_video,
            ],
            text=True,
            timeout=10,
        ).strip()
        return float(out)
    except Exception:
        return None


def resolver_processing(caminho_video: str, modo: str = "auto", fps: float | None = None):
    """Define o bloco `processing` da Interactions API (static fps=4 para clipes <=20s; agentic para longos)."""
    if fps is not None:
        return {"type": "static", "fps": fps}, f"static (fps={fps})"
    if modo == "static":
        return {"type": "static", "fps": FPS_CLIPE_CURTO}, f"static (fps={FPS_CLIPE_CURTO})"
    if modo == "agentic":
        return "agentic", "agentic"

    duracao = obter_duracao_video(caminho_video)
    if duracao is not None and duracao <= LIMITE_CLIPE_CURTO_S:
        return {"type": "static", "fps": FPS_CLIPE_CURTO}, f"static (fps={FPS_CLIPE_CURTO}, auto <= {LIMITE_CLIPE_CURTO_S:.0f}s)"
    return "agentic", "agentic (auto > 20s)"


def analisar_video(
    caminho_video: str,
    pergunta: str,
    modelo: str = MODELO_PADRAO,
    modo: str = "auto",
    fps: float | None = None,
    thinking_level: str | None = None,
) -> str:
    """Envia vídeo para a Gemini Interactions API com gemini-4-neon (static fps=4 em clipes curtos; agentic em episódios)."""
    api_key = carregar_chave_env()
    client = genai.Client(api_key=api_key)

    processing_cfg, desc_modo = resolver_processing(caminho_video, modo=modo, fps=fps)
    nivel = thinking_level or ("low" if isinstance(processing_cfg, dict) else "medium")

    print(f"Enviando vídeo para Files API: {caminho_video}...", flush=True)
    arquivo = client.files.upload(file=caminho_video)

    # Aguarda processamento do vídeo no servidor
    while getattr(arquivo.state, "name", str(arquivo.state)) == "PROCESSING":
        time.sleep(3)
        arquivo = client.files.get(name=arquivo.name)

    estado = getattr(arquivo.state, "name", str(arquivo.state))
    if estado != "ACTIVE":
        raise RuntimeError(f"Falha ao processar vídeo na Files API (estado={estado}).")

    print(f"Analisando vídeo (modelo={modelo}, modo={desc_modo}, thinking={nivel})...", flush=True)
    video_input = {
        "type": "video",
        "uri": arquivo.uri,
        "processing": processing_cfg,
    }
    if getattr(arquivo, "mime_type", None):
        video_input["mime_type"] = arquivo.mime_type

    try:
        interaction = client.interactions.create(
            model=modelo,
            input=[
                video_input,
                {
                    "type": "text",
                    "text": pergunta,
                },
            ],
            generation_config={"thinking_level": nivel},
        )
        texto = getattr(interaction, "output_text", None)
        if not texto and hasattr(interaction, "outputs"):
            partes = [getattr(o, "text", "") for o in interaction.outputs if getattr(o, "text", "")]
            texto = "\n".join(partes)
        return texto or str(interaction)
    finally:
        # Remove arquivo temporário da Files API para manter o armazenamento limpo
        try:
            client.files.delete(name=arquivo.name)
        except Exception:
            pass


if __name__ == "__main__":
    prompt_padrao = (
        "Assista e ouça atentamente todo o vídeo em PT-BR e faça uma auditoria rigorosa listando com timestamps exatos (MM:SS) apenas problemas reais nas 5 categorias abaixo:\n"
        "1. CONSISTÊNCIA VOCAL & ÁUDIO: troca ou deriva de voz (mesmo personagem mudando de gênero/timbre/idade entre falas), voz masculina/feminina trocada, dessincronização labial (boca congelada falando ou personagem errado mexendo a boca), áudio adiantado/atrasado, cortes abruptos de fala ou salto de volume.\n"
        "2. IDENTIDADE & CONTINUIDADE: rosto/roupa/colar mudando de cor ou formato, objetos sumindo no ar, elemento futuro aparecendo antes da hora.\n"
        "3. FÍSICA & ANATOMIA: dedos/mãos derretendo, objetos atravessando sólidos ou violando gravidade, deformação nos últimos 0.5s de clipes.\n"
        "4. TRANSIÇÕES & ESTABILIDADE: cintilação forte, travadas/pulos de imagem, quadros pretos/brancos anômalos nas emendas (especialmente 00:04 e últimos 8s).\n"
        "5. TEXTO & CARTÕES: texto distorcido ou desalinhado nos cartões."
    )

    parser = argparse.ArgumentParser(
        description="Auditoria audiovisual via Gemini 4 Neon (static fps=4 para clipes <=20s; agentic para episódios)."
    )
    parser.add_argument("video", help="Caminho do arquivo MP4.")
    parser.add_argument("pergunta", nargs="?", default=prompt_padrao, help="Prompt de auditoria (opcional).")
    parser.add_argument("modelo_pos", nargs="?", default=None, help="Modelo posicional retrocompatível (opcional).")
    parser.add_argument("--modelo", default=None, help=f"Modelo Gemini (padrão: {MODELO_PADRAO}).")
    parser.add_argument("--modo", choices=["auto", "static", "agentic"], default="auto", help="Modo de processamento.")
    parser.add_argument("--fps", type=float, default=None, help="Taxa de amostragem customizada em modo static (ex.: 4).")
    parser.add_argument("--thinking", choices=["low", "medium", "high"], default=None, help="Nível de raciocínio (padrão: low em clipes, medium em episódios).")
    args = parser.parse_args()

    modelo_final = args.modelo or args.modelo_pos or MODELO_PADRAO
    resultado = analisar_video(
        args.video,
        args.pergunta,
        modelo=modelo_final,
        modo=args.modo,
        fps=args.fps,
        thinking_level=args.thinking,
    )
    print("\n=== RELATÓRIO AUDITORIA AUDIOVISUAL (GEMINI 4 NEON) ===")
    print(resultado)
