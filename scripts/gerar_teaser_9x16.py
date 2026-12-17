import os
import re
import shutil
import subprocess
import wave
from pathlib import Path
import imageio_ffmpeg

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
ROOT = Path(__file__).resolve().parent.parent
TMP_BASE = ROOT / "_tmp_teasers_234"
OUT_DIR = ROOT / "Youtube" / "shorts"
AVATAR_SRC = ROOT / "Youtube" / "artes" / "avatar_raizes_e_asas.jpg"
TRILHA = ROOT / "assets" / "trilhas" / "trilha_ep01.mp3"

TEASERS = {
    "ep02": {
        "src": ROOT / "Youtube" / "ep02_a_trilha_da_onca.mp4",
        "dst": OUT_DIR / "teaser02_ep02_planejamento.mp4",
        "badge": "RAÍZES & ASAS  •  TEASER EP. 02",
        "cta_titulo": "Descubra como Apoêna salvou o Cerrado!",
        "cta_pill": "Assista ao Ep. 02 Completo",
        "bg_cta_t": 195.0,
        "legendas": [
            "No coração do Cerrado brasileiro,\\No {\\c&H007ED3F4&}Barão Cinza{\\c&H00E6F4FA&} voltou com um trator gigante!",
            "Apoêna tentou replantar tudo com pressa...\\Nmas as mudinhas começaram a {\\c&H007ED3F4&}murchar{\\c&H00E6F4FA&}!",
            "Até que uma sábia {\\c&H007ED3F4&}onça-pintada{\\c&H00E6F4FA&} revelou\\No segredo das ilhas de vegetação!",
            "Será que o {\\c&H007ED3F4&}planejamento{\\c&H00E6F4FA&}\\Nvai salvar o Cerrado?",
        ],
        # 7 planos 100% SEM fala labial (PySceneDetect): (t_src, x_ini, x_fim)
        "planos": [
            (6.0, 500, 720),    # Plano 2: Chegada ao Cerrado
            (26.0, 620, 780),   # Plano 4: Trator gigante do Barão Cinza
            (46.0, 480, 700),   # Plano 6: Terra seca
            (85.0, 520, 740),   # Plano 10: Mudinhas murchando
            (65.0, 540, 760),   # Plano 8: Jara, a sábia Onça-Pintada
            (133.0, 500, 760),  # Plano 15: Ilhas de vegetação / turma do Cerrado
            (195.0, 656, 656),  # Plano 22: Segunda semente acendendo!
        ],
    },
    "ep03": {
        "src": ROOT / "Youtube" / "ep03_a_cidade_na_arvore.mp4",
        "dst": OUT_DIR / "teaser03_ep03_criatividade.mp4",
        "badge": "RAÍZES & ASAS  •  TEASER EP. 03",
        "cta_titulo": "Descubra o poder da criatividade na Mata Atlântica!",
        "cta_pill": "Assista ao Ep. 03 Completo",
        "bg_cta_t": 199.0,
        "legendas": [
            "Na Mata Atlântica, blocos cinzentos\\Nestão apertando toda a {\\c&H007ED3F4&}floresta{\\c&H00E6F4FA&}!",
            "Apoêna tentou construir um abrigo natural...\\Nmas o {\\c&H007ED3F4&}vento{\\c&H00E6F4FA&} derrubou tudo!",
            "Foi quando um {\\c&H007ED3F4&}tucano colorido{\\c&H00E6F4FA&} trouxe\\Numa ideia cheia de criatividade!",
            "Será que humanos e natureza podem\\Nviver em {\\c&H007ED3F4&}harmonia{\\c&H00E6F4FA&}?",
        ],
        "planos": [
            (6.0, 500, 720),    # Plano 2: Chegada à Mata Atlântica
            (24.0, 620, 780),   # Plano 4: Cidade cinza do Barão
            (43.0, 480, 700),   # Plano 6: Floresta apertada
            (78.0, 520, 740),   # Plano 10: Abrigo natural derrubado pelo vento
            (61.0, 540, 760),   # Plano 8: Ybytu, o Tucano colorido
            (129.0, 500, 760),  # Plano 15: Construindo a vila ecológica
            (199.0, 656, 656),  # Plano 22: Terceira semente acendendo!
        ],
    },
    "ep04": {
        "src": ROOT / "Youtube" / "ep04_a_travessia_do_fogo.mp4",
        "dst": OUT_DIR / "teaser04_ep04_persistencia.mp4",
        "badge": "RAÍZES & ASAS  •  TEASER EP. 04",
        "cta_titulo": "Descubra como Apoêna protegeu o Pantanal!",
        "cta_pill": "Assista ao Ep. 04 Completo",
        "bg_cta_t": 218.0,
        "legendas": [
            "No Pantanal, uma máquina fumacenta está\\N{\\c&H007ED3F4&}secando{\\c&H00E6F4FA&} o capim e espantando os animais!",
            "Apoêna correu com água sem parar...\\Nmas o {\\c&H007ED3F4&}cansaço{\\c&H00E6F4FA&} quase venceu!",
            "Até que uma sábia {\\c&H007ED3F4&}tartaruga{\\c&H00E6F4FA&} ensinou\\Na força de um passo constante de cada vez!",
            "Será que a {\\c&H007ED3F4&}persistência{\\c&H00E6F4FA&} vai salvar\\Nas águas do Pantanal?",
        ],
        "planos": [
            (7.0, 500, 720),    # Plano 2: Chegada ao Pantanal
            (28.0, 620, 780),   # Plano 4: Máquina fumacenta do Barão
            (48.0, 480, 700),   # Plano 6: Capim seco e fumaça
            (84.0, 520, 740),   # Plano 10: Apoêna cansado na primeira tentativa
            (67.0, 540, 760),   # Plano 8: Teima, a sábia Tartaruga
            (145.0, 500, 760),  # Plano 15: Equipe abrindo canais de água
            (218.0, 656, 656),  # Plano 22: Quarta semente acendendo!
        ],
    },
}


def fmt_ass(sec: float) -> str:
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def produzir_teaser(ep_id: str):
    cfg = TEASERS[ep_id]
    ep_dir = (TMP_BASE / ep_id).resolve()
    ep_dir.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    print(f"\n================ PRODUZINDO TEASER {ep_id.upper()} ================", flush=True)

    # 1. Limpar e acelerar levemente (1.08x) as 4 locuções Aoede
    locs, durs = [], []
    for i in range(1, 5):
        src_w = ep_dir / f"loc{i}.wav"
        dst_w = ep_dir / f"loc{i}_clean.wav"
        subprocess.run([
            FFMPEG, "-y", "-i", str(src_w),
            "-af", (
                "silenceremove=start_periods=1:start_threshold=-45dB:detection=peak,"
                "areverse,silenceremove=start_periods=1:start_threshold=-45dB:detection=peak,areverse,"
                "atempo=1.08,aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
                "highpass=f=90,loudnorm=I=-15.5:TP=-1.5:LRA=7"
            ),
            "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(dst_w),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with wave.open(str(dst_w), "rb") as wf:
            durs.append(wf.getnframes() / wf.getframerate())
        locs.append(dst_w)

    # 2. Montar áudio contínuo (voz + trilha única com sidechain auto-ducking)
    t_cur = 0.25
    janelas, delays = [], []
    for d in durs:
        janelas.append((t_cur, t_cur + d))
        delays.append(int(t_cur * 1000))
        t_cur += d + 0.30
    dur_miolo = t_cur + 0.25

    voz_full = ep_dir / "voz_full.wav"
    fc_v = (
        f"anullsrc=r=48000:cl=stereo:d={dur_miolo:.3f}[sil];"
        f"[0:a]adelay={delays[0]}|{delays[0]}[v1];"
        f"[1:a]adelay={delays[1]}|{delays[1]}[v2];"
        f"[2:a]adelay={delays[2]}|{delays[2]}[v3];"
        f"[3:a]adelay={delays[3]}|{delays[3]}[v4];"
        f"[sil][v1][v2][v3][v4]amix=inputs=5:duration=first:normalize=0[out]"
    )
    subprocess.run([FFMPEG, "-y", "-i", str(locs[0]), "-i", str(locs[1]), "-i", str(locs[2]), "-i", str(locs[3]), "-filter_complex", fc_v, "-map", "[out]", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(voz_full)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    audio_miolo = ep_dir / "audio_miolo.wav"
    fc_m = (
        f"[0:a]atrim=4.0:{4.0 + dur_miolo:.3f},asetpts=PTS-STARTPTS,volume=0.34,"
        f"afade=t=in:st=0:d=0.45,afade=t=out:st={dur_miolo - 0.45:.3f}:d=0.45[mus];"
        f"[1:a]asplit=2[v_sc][v_mix];"
        f"[mus][v_sc]sidechaincompress=threshold=0.03:ratio=5:attack=40:release=350[mus_duck];"
        f"[mus_duck][v_mix]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16.0:TP=-1.5:LRA=8[out]"
    )
    subprocess.run([FFMPEG, "-y", "-i", str(TRILHA), "-i", str(voz_full), "-filter_complex", fc_m, "-map", "[out]", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(audio_miolo)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # 3. Distribuir 7 planos sem fala labial ao longo de dur_miolo
    # Bloco 1 -> 2 planos | Bloco 2 -> 2 planos | Bloco 3 -> 1 plano longo no Guardião | Bloco 4 -> 2 planos (ação + semente)
    b1_end = janelas[0][1] + 0.15
    b2_end = janelas[1][1] + 0.15
    b3_end = janelas[2][1] + 0.15
    bordas = [0.0, b1_end * 0.5, b1_end, (b1_end + b2_end) * 0.5, b2_end, b3_end, (b3_end + dur_miolo) * 0.5, dur_miolo]

    partes = []
    for idx, (t_src, x0, x1) in enumerate(cfg["planos"]):
        d = bordas[idx + 1] - bordas[idx]
        p = ep_dir / f"p_{idx + 1}.mp4"
        x_expr = f"{x0}+(t/{d:.3f})*({x1 - x0})" if x1 != x0 else str(x0)
        subprocess.run([
            FFMPEG, "-y", "-ss", f"{t_src:.2f}", "-i", str(cfg["src"]), "-t", f"{d:.3f}", "-an",
            "-vf", f"crop=608:1080:'{x_expr}':0,scale=1080:1920:flags=lanczos,setsar=1:1",
            "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.0", "-pix_fmt", "yuv420p",
            "-r", "24", "-video_track_timescale", "12288", "-crf", "16", "-preset", "fast", str(p),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        partes.append(p)

    ct_v = ep_dir / "cv.txt"
    ct_v.write_text("\n".join(f"file '{p.as_posix()}'" for p in partes) + "\n", encoding="utf-8")
    vid_mudo = ep_dir / "vid_mudo.mp4"
    subprocess.run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(ct_v), "-c", "copy", str(vid_mudo)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # 4. Legendas ASS
    ass = ep_dir / f"{ep_id}.ass"
    linhas = [
        "[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Rail,Segoe UI,56,&H00E6F4FA,&H007ED3F4,&H0010160D,&H6610160D,-1,0,0,0,100,100,0,0,1,5,3,2,70,130,360,1",
        "Style: Badge,Segoe UI,30,&H00E6F4FA,&H007ED3F4,&H0010160D,&H8810160D,-1,0,0,0,100,100,2,0,3,10,0,8,40,40,150,1", "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        f"Dialogue: 1,0:00:00.00,{fmt_ass(dur_miolo - 0.10)},Badge,,0,0,0,,{{\\fad(250,250)}}{cfg['badge']}",
    ]
    for (t0, t1), txt in zip(janelas, cfg["legendas"]):
        linhas.append(f"Dialogue: 0,{fmt_ass(t0)},{fmt_ass(t1 + 0.15)},Rail,,0,0,0,,{{\\fad(150,120)}}{txt}")
    ass.write_text("\n".join(linhas) + "\n", encoding="utf-8")

    ass_esc = ass.as_posix().replace(":", "\\:")
    miolo_mp4 = ep_dir / "miolo_final.mp4"
    subprocess.run([
        FFMPEG, "-y", "-i", str(vid_mudo), "-i", str(audio_miolo),
        "-map", "0:v:0", "-map", "1:a:0",
        "-vf", f"ass='{ass_esc}',fade=t=in:st=0:d=0.25,fade=t=out:st={dur_miolo - 0.35:.2f}:d=0.35",
        "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.0", "-pix_fmt", "yuv420p",
        "-r", "24", "-video_track_timescale", "12288", "-crf", "17", "-preset", "fast",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest", str(miolo_mp4),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # 5. CTA animado 3.6s no HyperFrames (continuando a mesma trilha!)
    cta_dir = ep_dir / "hf_cta"
    (cta_dir / "assets" / "img").mkdir(parents=True, exist_ok=True)
    (cta_dir / "assets" / "audio").mkdir(parents=True, exist_ok=True)
    shutil.copy2(AVATAR_SRC, cta_dir / "assets" / "img" / "avatar.jpg")
    subprocess.run([FFMPEG, "-y", "-ss", str(cfg["bg_cta_t"]), "-i", str(cfg["src"]), "-frames:v", "1", "-q:v", "2", str(cta_dir / "assets" / "img" / "bg_cta.jpg")], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t_off = 4.0 + dur_miolo
    subprocess.run([FFMPEG, "-y", "-i", str(TRILHA), "-af", f"atrim={t_off:.2f}:{t_off + 3.60:.2f},asetpts=PTS-STARTPTS,volume=0.34,afade=t=in:st=0:d=0.35,afade=t=out:st=2.5:d=1.1", "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "48000", "-ac", "2", str(cta_dir / "assets" / "audio" / "cta.mp3")], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    html = f"""<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      :root {{ --canvas-deep: #0d1610; --linen: #faf4e6; --gold: #d4af66; }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body, #root {{ width: 1080px; height: 1920px; overflow: hidden; background: var(--canvas-deep); font-family: "Segoe UI", Arial, sans-serif; }}
      #cta-card {{ position: absolute; inset: 0; width: 1080px; height: 1920px; display: flex; align-items: center; justify-content: center; }}
      .cta-bg {{ position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; object-position: 50% 50%; opacity: 0.36; }}
      .cta-scrim {{ position: absolute; inset: 0; background: radial-gradient(circle at center, rgba(20, 36, 26, 0.55) 0%, rgba(13, 22, 16, 0.94) 85%); }}
      .cta-box {{ position: relative; width: 880px; margin-top: -120px; display: flex; flex-direction: column; align-items: center; text-align: center; gap: 34px; }}
      .cta-ring {{ width: 220px; height: 220px; border-radius: 50%; padding: 6px; background: linear-gradient(135deg, #e5c683, #a8803c); box-shadow: 0 18px 45px rgba(0, 0, 0, 0.5); }}
      .cta-ring img {{ width: 100%; height: 100%; border-radius: 50%; object-fit: cover; display: block; }}
      .cta-title {{ font-family: Georgia, "Times New Roman", serif; font-size: 60px; line-height: 1.24; font-weight: 700; color: var(--linen); text-shadow: 0 4px 16px rgba(0, 0, 0, 0.55); }}
      .cta-pill {{ font-size: 34px; font-weight: 700; color: #0d1610; background: linear-gradient(135deg, #f4d37e, #d4af66); padding: 20px 44px; border-radius: 999px; box-shadow: 0 12px 28px rgba(0, 0, 0, 0.45); }}
      .cta-brand {{ font-size: 30px; letter-spacing: 0.08em; color: #e6d3a7; text-transform: uppercase; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="3.600" data-width="1080" data-height="1920" data-fps="24">
      <div id="cta-card">
        <img class="cta-bg" src="assets/img/bg_cta.jpg" alt="" />
        <div class="cta-scrim"></div>
        <div class="cta-box">
          <div id="cta-ring" class="cta-ring"><img src="assets/img/avatar.jpg" alt="" /></div>
          <div id="cta-t" class="cta-title">{cfg['cta_titulo']}</div>
          <div id="cta-p" class="cta-pill">{cfg['cta_pill']}</div>
          <div id="cta-b" class="cta-brand">Raízes &amp; Asas  •  Tela Segura</div>
        </div>
      </div>
      <audio id="cta-audio" class="clip" data-start="0" data-duration="3.600" data-track-index="1" src="assets/audio/cta.mp3"></audio>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#cta-card", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.35, ease: "power2.out" }}, 0.0);
      tl.fromTo("#cta-ring", {{ opacity: 0, scale: 0.85 }}, {{ opacity: 1, scale: 1, duration: 0.5, ease: "power3.out" }}, 0.2);
      tl.fromTo("#cta-t", {{ opacity: 0, y: 18 }}, {{ opacity: 1, y: 0, duration: 0.55, ease: "power3.out" }}, 0.4);
      tl.fromTo("#cta-p", {{ opacity: 0, scale: 0.92 }}, {{ opacity: 1, scale: 1, duration: 0.5, ease: "back.out(1.4)" }}, 0.7);
      tl.fromTo("#cta-b", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.45 }}, 1.0);
      tl.to("#cta-card", {{ opacity: 0, duration: 0.45, ease: "power2.in" }}, 3.15);
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
"""
    (cta_dir / "index.html").write_text(html, encoding="utf-8")
    cmd = ["npx.cmd" if os.name == "nt" else "npx", "hyperframes"]
    subprocess.run([*cmd, "check", "--json"], cwd=str(cta_dir), check=True, capture_output=True, text=True)
    cta_raw = ep_dir / "cta_raw.mp4"
    subprocess.run([*cmd, "render", ".", "-o", str(cta_raw), "-f", "24", "-q", "looks"], cwd=str(cta_dir), check=True, capture_output=True, text=True)
    cta_al = ep_dir / "cta_aligned.mp4"
    subprocess.run([
        FFMPEG, "-y", "-i", str(cta_raw), "-vf", "setsar=1:1",
        "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.0", "-pix_fmt", "yuv420p",
        "-r", "24", "-video_track_timescale", "12288", "-crf", "17", "-preset", "fast",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", str(cta_al),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # 6. Concat lossless + validação técnica
    ct_f = ep_dir / "cf.txt"
    ct_f.write_text(f"file '{miolo_mp4.as_posix()}'\nfile '{cta_al.as_posix()}'\n", encoding="utf-8")
    subprocess.run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(ct_f), "-c", "copy", "-movflags", "+faststart", str(cfg["dst"])], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    r_err = subprocess.run([FFMPEG, "-v", "error", "-i", str(cfg["dst"]), "-f", "null", "-"], capture_output=True, text=True)
    r_eb = subprocess.run([FFMPEG, "-i", str(cfg["dst"]), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    dur = re.search(r"Duration:\s+([0-9:.]+)", r_eb.stderr).group(1)
    lufs = re.findall(r"I:\s+(-?\d+\.\d+)\s+LUFS", r_eb.stderr)[-1]
    status_err = "0 ERROS" if not r_err.stderr.strip() else f"ERROS: {r_err.stderr.strip()[:120]}"
    print(f"CONCLUÍDO {ep_id.upper()}: {cfg['dst'].name} | {dur} | {lufs} LUFS | {status_err}", flush=True)


def main():
    for ep in ["ep02", "ep03", "ep04"]:
        produzir_teaser(ep)


if __name__ == "__main__":
    main()
