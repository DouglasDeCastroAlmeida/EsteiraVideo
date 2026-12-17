import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
import imageio_ffmpeg

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
ROOT = Path(__file__).resolve().parent.parent
TMP_BASE = ROOT / "_tmp_hf_cards"
BACKUP_DIR = ROOT / "youtube2"
AVATAR_SRC = ROOT / "Youtube" / "artes" / "avatar_raizes_e_asas.jpg"
TRILHA_INTRO = ROOT / "assets" / "trilhas" / "trilha_ep01.mp3"
TRILHA_OUTRO = ROOT / "assets" / "trilhas" / "Aakash Gandhi - Journeyman.mp3"

EPISODIOS = {
    "ep02": {
        "arquivo": "ep02_a_trilha_da_onca.mp4",
        "titulo": "Episódio 02 — A Trilha da Onça",
        "valor": "Planejamento",
        "pergunta": "Qual é o seu planejamento para esta semana?",
        "proximo": "Conte nos comentários e acompanhe Apoêna na Mata Atlântica no próximo capítulo!",
    },
    "ep03": {
        "arquivo": "ep03_a_cidade_na_arvore.mp4",
        "titulo": "Episódio 03 — A Cidade na Árvore",
        "valor": "Criatividade",
        "pergunta": "Qual foi a ideia mais criativa que você já teve?",
        "proximo": "Conte nos comentários e acompanhe Apoêna no Pantanal no próximo capítulo!",
    },
    "ep04": {
        "arquivo": "ep04_a_travessia_do_fogo.mp4",
        "titulo": "Episódio 04 — A Travessia do Fogo",
        "valor": "Persistência",
        "pergunta": "Qual foi a vez em que você ou sua família precisaram ser mais persistentes?",
        "proximo": "Conte nos comentários e acompanhe Apoêna nos Pampas no próximo capítulo!",
    },
}


def obter_duracao_segundos(video_path: Path) -> float:
    r = subprocess.run([FFMPEG, "-i", str(video_path)], capture_output=True, text=True)
    for line in r.stderr.splitlines():
        if "Duration:" in line:
            trecho = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = trecho.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    raise RuntimeError(f"Não foi possível ler duração de {video_path}")


def extrair_frame(video_path: Path, timestamp: float, dst_jpg: Path):
    subprocess.run(
        [
            FFMPEG, "-y", "-ss", f"{timestamp:.2f}", "-i", str(video_path),
            "-frames:v", "1", "-q:v", "2", str(dst_jpg),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )


def preparar_audio_card(trilha_src: Path, dst_mp3: Path, dur: float, fade_in: float, fade_out: float):
    af = (
        f"atrim=0:{dur:.3f},asetpts=PTS-STARTPTS,"
        f"afade=t=in:st=0:d={fade_in:.2f},"
        f"afade=t=out:st={dur - fade_out:.2f}:d={fade_out:.2f},"
        f"volume=0.35"
    )
    subprocess.run(
        [
            FFMPEG, "-y", "-i", str(trilha_src),
            "-af", af,
            "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            str(dst_mp3),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )


def criar_html_intro(ep_info: dict) -> str:
    return f"""<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      :root {{
        --canvas-deep: #0d1610;
        --linen: #faf4e6;
        --gold: #d4af66;
      }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body, #root {{
        width: 1920px;
        height: 1080px;
        overflow: hidden;
        background: var(--canvas-deep);
        font-family: Georgia, "Times New Roman", serif;
      }}
      .title-card {{
        position: absolute;
        inset: 0;
        width: 1920px;
        height: 1080px;
        display: flex;
        align-items: center;
        justify-content: center;
      }}
      .title-bg {{
        position: absolute;
        inset: 0;
        width: 1920px;
        height: 1080px;
        object-fit: cover;
        opacity: 0.34;
      }}
      .title-scrim {{
        position: absolute;
        inset: 0;
        background: radial-gradient(circle at center, rgba(20, 36, 26, 0.55) 0%, rgba(13, 22, 16, 0.92) 85%);
      }}
      .title-content {{
        position: relative;
        display: flex;
        flex-direction: column;
        align-items: center;
        text-align: center;
        gap: 20px;
      }}
      .emblem-ring {{
        width: 210px;
        height: 210px;
        border-radius: 50%;
        padding: 6px;
        background: linear-gradient(135deg, #e5c683, #a8803c);
        box-shadow: 0 18px 45px rgba(0, 0, 0, 0.45);
      }}
      .emblem-ring img {{
        width: 100%;
        height: 100%;
        border-radius: 50%;
        object-fit: cover;
        display: block;
      }}
      .brand-name {{
        font-size: 92px;
        font-weight: 700;
        color: var(--linen);
        letter-spacing: 0.02em;
        text-shadow: 0 4px 18px rgba(0, 0, 0, 0.45);
      }}
      .gold-line {{
        width: 440px;
        height: 4px;
        background: linear-gradient(90deg, transparent, var(--gold), transparent);
      }}
      .ep-title {{
        font-size: 46px;
        color: #f0dfb8;
        font-weight: 400;
      }}
      .val-pill {{
        font-family: "Segoe UI", Arial, sans-serif;
        font-size: 30px;
        font-weight: 600;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: var(--linen);
        background: rgba(43, 77, 55, 0.85);
        border: 2px solid rgba(212, 175, 102, 0.8);
        padding: 12px 36px;
        border-radius: 999px;
      }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="4.500" data-width="1920" data-height="1080" data-fps="24">
      <div id="inner-intro" class="title-card">
        <img class="title-bg" src="assets/img/bg_intro.jpg" alt="" />
        <div class="title-scrim"></div>
        <div class="title-content">
          <div id="t-emblem" class="emblem-ring"><img src="assets/img/avatar.jpg" alt="" /></div>
          <div id="t-brand" class="brand-name">Raízes &amp; Asas</div>
          <div id="t-line" class="gold-line"></div>
          <div id="t-ep" class="ep-title">{ep_info["titulo"]}</div>
          <div id="t-val" class="val-pill">A Jornada de Apoêna  •  {ep_info["valor"]}</div>
        </div>
      </div>
      <audio id="intro-audio" class="clip" data-start="0" data-duration="4.500" data-track-index="1" src="assets/audio/intro.mp3"></audio>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#t-emblem", {{ opacity: 0, scale: 0.85 }}, {{ opacity: 1, scale: 1, duration: 0.9, ease: "power3.out" }}, 0.2);
      tl.fromTo("#t-brand", {{ opacity: 0, y: 18 }}, {{ opacity: 1, y: 0, duration: 0.75, ease: "power3.out" }}, 0.55);
      tl.fromTo("#t-line", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.7, ease: "power2.out" }}, 0.85);
      tl.fromTo("#t-ep", {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.7, ease: "power3.out" }}, 1.1);
      tl.fromTo("#t-val", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power2.out" }}, 1.45);
      tl.to("#inner-intro", {{ opacity: 0, duration: 0.45, ease: "power2.in" }}, 4.05);
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
"""


def criar_html_outro(ep_info: dict) -> str:
    return f"""<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      :root {{
        --canvas-deep: #0d1610;
        --linen: #faf4e6;
        --gold: #d4af66;
      }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body, #root {{
        width: 1920px;
        height: 1080px;
        overflow: hidden;
        background: var(--canvas-deep);
        font-family: Georgia, "Times New Roman", serif;
      }}
      .end-card {{
        position: absolute;
        inset: 0;
        width: 1920px;
        height: 1080px;
        display: flex;
        align-items: center;
        justify-content: center;
      }}
      .title-bg {{
        position: absolute;
        inset: 0;
        width: 1920px;
        height: 1080px;
        object-fit: cover;
        opacity: 0.34;
      }}
      .end-scrim {{
        position: absolute;
        inset: 0;
        background: linear-gradient(180deg, rgba(13, 22, 16, 0.88) 0%, rgba(20, 36, 26, 0.78) 55%, rgba(13, 22, 16, 0.94) 100%);
      }}
      .end-content {{
        position: relative;
        width: 1460px;
        margin-top: -150px;
        display: flex;
        flex-direction: column;
        align-items: center;
        text-align: center;
        gap: 28px;
      }}
      .val-pill {{
        font-family: "Segoe UI", Arial, sans-serif;
        font-size: 30px;
        font-weight: 600;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: var(--linen);
        background: rgba(43, 77, 55, 0.85);
        border: 2px solid rgba(212, 175, 102, 0.8);
        padding: 12px 36px;
        border-radius: 999px;
      }}
      .end-question {{
        font-size: 62px;
        line-height: 1.28;
        font-weight: 700;
        color: var(--linen);
        text-shadow: 0 4px 16px rgba(0, 0, 0, 0.5);
      }}
      .end-sub {{
        font-family: "Segoe UI", Arial, sans-serif;
        font-size: 32px;
        color: #e6d3a7;
      }}
      .end-brand {{
        margin-top: 12px;
        display: flex;
        align-items: center;
        gap: 18px;
        font-family: "Segoe UI", Arial, sans-serif;
        font-size: 30px;
        color: var(--linen);
        opacity: 0.92;
      }}
      .end-brand img {{
        width: 64px;
        height: 64px;
        border-radius: 50%;
        border: 2px solid var(--gold);
      }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="7.500" data-width="1920" data-height="1080" data-fps="24">
      <div id="inner-outro" class="end-card">
        <img class="title-bg" src="assets/img/bg_outro.jpg" alt="" />
        <div class="end-scrim"></div>
        <div class="end-content">
          <div id="e-tag" class="val-pill">Conversa em Família</div>
          <div id="e-q" class="end-question">{ep_info["pergunta"]}</div>
          <div id="e-sub" class="end-sub">{ep_info["proximo"]}</div>
          <div id="e-brand" class="end-brand"><img src="assets/img/avatar.jpg" alt="" /><span>Raízes &amp; Asas  •  Tela Segura</span></div>
        </div>
      </div>
      <audio id="outro-audio" class="clip" data-start="0" data-duration="7.500" data-track-index="1" src="assets/audio/outro.mp3"></audio>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#inner-outro", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.45, ease: "power2.out" }}, 0.0);
      tl.fromTo("#e-tag", {{ opacity: 0, y: 12 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power3.out" }}, 0.35);
      tl.fromTo("#e-q", {{ opacity: 0, y: 18 }}, {{ opacity: 1, y: 0, duration: 0.8, ease: "power3.out" }}, 0.7);
      tl.fromTo("#e-sub", {{ opacity: 0, y: 12 }}, {{ opacity: 1, y: 0, duration: 0.7, ease: "power2.out" }}, 1.2);
      tl.fromTo("#e-brand", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.7, ease: "power2.out" }}, 1.65);
      tl.to("#inner-outro", {{ opacity: 0, duration: 0.6, ease: "power2.in" }}, 6.9);
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
"""


def rodar_hyperframes(args: list[str], cwd: Path):
    cmd = ["npx.cmd" if os.name == "nt" else "npx", "hyperframes", *args]
    r = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout)
        print(r.stderr, file=sys.stderr)
        raise RuntimeError(f"Falha no comando: {' '.join(cmd)}")
    return r.stdout


def alinhar_cartao_para_concat(src_mp4: Path, dst_mp4: Path):
    """Adequa apenas o cartão renderizado ao perfil exato do miolo (High@L4.0, yuvj420p, 24fps, timescale 12288, AAC 48kHz)."""
    subprocess.run(
        [
            FFMPEG, "-y", "-i", str(src_mp4),
            "-vf", "setsar=1:1",
            "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.0",
            "-pix_fmt", "yuvj420p", "-r", "24", "-video_track_timescale", "12288",
            "-crf", "17", "-preset", "medium",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            str(dst_mp4),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )


def embalar_episodio(ep_id: str):
    info = EPISODIOS[ep_id]
    yt_video = ROOT / "Youtube" / info["arquivo"]
    backup_video = BACKUP_DIR / f"{ep_id}_original.mp4"

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    if not backup_video.exists():
        print(f"[{ep_id}] Salvando cópia de segurança do original em {backup_video.name}...", flush=True)
        shutil.copy2(yt_video, backup_video)
    else:
        print(f"[{ep_id}] Usando original preservado em {backup_video.name}.", flush=True)

    dur = obter_duracao_segundos(backup_video)
    print(f"[{ep_id}] Duração do miolo original: {dur:.2f}s", flush=True)

    ep_dir = TMP_BASE / ep_id
    intro_dir = ep_dir / "intro"
    outro_dir = ep_dir / "outro"
    renders_dir = ep_dir / "_renders"
    for d in [intro_dir / "assets" / "img", intro_dir / "assets" / "audio",
              outro_dir / "assets" / "img", outro_dir / "assets" / "audio",
              renders_dir]:
        d.mkdir(parents=True, exist_ok=True)

    # 1. Assets de imagem e áudio
    shutil.copy2(AVATAR_SRC, intro_dir / "assets" / "img" / "avatar.jpg")
    shutil.copy2(AVATAR_SRC, outro_dir / "assets" / "img" / "avatar.jpg")
    extrair_frame(backup_video, 2.5, intro_dir / "assets" / "img" / "bg_intro.jpg")
    extrair_frame(backup_video, max(0.0, dur - 3.5), outro_dir / "assets" / "img" / "bg_outro.jpg")

    preparar_audio_card(TRILHA_INTRO, intro_dir / "assets" / "audio" / "intro.mp3", dur=4.5, fade_in=0.6, fade_out=0.8)
    preparar_audio_card(TRILHA_OUTRO, outro_dir / "assets" / "audio" / "outro.mp3", dur=7.5, fade_in=0.7, fade_out=1.8)

    # 2. HTMLs HyperFrames
    (intro_dir / "index.html").write_text(criar_html_intro(info), encoding="utf-8")
    (outro_dir / "index.html").write_text(criar_html_outro(info), encoding="utf-8")

    # 3. Validação com hyperframes check --json
    for nome, pasta in [("intro", intro_dir), ("outro", outro_dir)]:
        print(f"[{ep_id}] Validando {nome} com hyperframes check...", flush=True)
        out = rodar_hyperframes(["check", "--json"], cwd=pasta)
        try:
            data = json.loads(out)
            erros = [e for e in data.get("errors", []) if e.get("severity") == "error"]
            if erros:
                raise RuntimeError(f"Erros no check de {ep_id}/{nome}: {erros}")
        except json.JSONDecodeError:
            pass

    # 4. Renderização dos cartões no HyperFrames (24fps)
    intro_raw = renders_dir / "intro_raw.mp4"
    outro_raw = renders_dir / "outro_raw.mp4"
    print(f"[{ep_id}] Renderizando Title Card (4.5s @ 24fps)...", flush=True)
    rodar_hyperframes(["render", ".", "-o", str(intro_raw), "-f", "24", "-q", "looks"], cwd=intro_dir)
    print(f"[{ep_id}] Renderizando End Card (7.5s @ 24fps)...", flush=True)
    rodar_hyperframes(["render", ".", "-o", str(outro_raw), "-f", "24", "-q", "looks"], cwd=outro_dir)

    # 5. Alinhamento técnico dos cartões ao perfil do miolo
    intro_al = renders_dir / "intro_aligned.mp4"
    outro_al = renders_dir / "outro_aligned.mp4"
    print(f"[{ep_id}] Alinhando cartões ao perfil High@L4.0 / timescale 12288...", flush=True)
    alinhar_cartao_para_concat(intro_raw, intro_al)
    alinhar_cartao_para_concat(outro_raw, outro_al)

    # 6. Junção lossless (-c copy)
    concat_txt = renders_dir / "concat_list.txt"
    linhas = [
        f"file '{intro_al.as_posix()}'",
        f"file '{backup_video.as_posix()}'",
        f"file '{outro_al.as_posix()}'",
    ]
    concat_txt.write_text("\n".join(linhas) + "\n", encoding="utf-8")

    out_tmp = renders_dir / f"{ep_id}_embalado.mp4"
    print(f"[{ep_id}] Concatenando sem recodificar o miolo (-c copy)...", flush=True)
    subprocess.run(
        [
            FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-c", "copy", "-movflags", "+faststart", str(out_tmp),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    shutil.move(str(out_tmp), str(yt_video))
    dur_final = obter_duracao_segundos(yt_video)
    print(f"[{ep_id}] CONCLUÍDO! {yt_video.name} -> {dur_final:.2f}s (esperado ~{dur + 12.0:.2f}s)", flush=True)


def main():
    alvos = sys.argv[1:] if len(sys.argv) > 1 else ["ep02", "ep03", "ep04"]
    for ep in alvos:
        if ep not in EPISODIOS:
            raise ValueError(f"Episódio desconhecido: {ep}")
        embalar_episodio(ep)


if __name__ == "__main__":
    main()
