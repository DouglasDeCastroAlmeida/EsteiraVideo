import json
import math
import re
import struct
import subprocess
import sys
import time
import wave
from pathlib import Path
import imageio_ffmpeg
from google import genai

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analisar_video_agentic import carregar_chave_env

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()


def mmss_para_seg(s: str) -> float:
    partes = s.strip().split(":")
    if len(partes) == 2:
        return int(partes[0]) * 60 + float(partes[1])
    if len(partes) == 3:
        return int(partes[0]) * 3600 + int(partes[1]) * 60 + float(partes[2])
    return float(s)


def medir_trecho_ffmpeg(wav_orig: Path, t0: float, t1: float, tmp_dir: Path, idx: int) -> dict:
    if t1 <= t0 + 0.25:
        return {"lufs": "N/A", "f0": 0.0, "graves": -99.0, "medios": -99.0, "agudos": -99.0}
    sw = tmp_dir / f"seg_{idx}.wav"
    subprocess.run(
        [FFMPEG, "-y", "-ss", f"{t0:.2f}", "-to", f"{t1:.2f}", "-i", str(wav_orig), "-ac", "1", "-ar", "16000", str(sw)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    r_eb = subprocess.run([FFMPEG, "-i", str(sw), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    m_i = re.findall(r"I:\s+(-?\d+\.\d+)\s+LUFS", r_eb.stderr)
    lufs = m_i[-1] if m_i else "N/A"

    with wave.open(str(sw), "rb") as wf:
        sr = wf.getframerate()
        raw = wf.readframes(wf.getnframes())
        samples = [x / 32768.0 for x in struct.unpack(f"<{len(raw)//2}h", raw)]
    win, hop = int(sr * 0.04), int(sr * 0.02)
    ml, xl = int(sr / 450) // 2, int(sr / 85) // 2
    f0s = []
    for st in range(0, len(samples) - win, hop):
        seg = samples[st : st + win]
        if sum(x * x for x in seg) / win < 0.0008:
            continue
        seg2 = seg[::2]
        n0 = sum(x * x for x in seg2) + 1e-9
        bl, bv = 0, -1.0
        for lag in range(ml, xl):
            r = sum(seg2[i] * seg2[i + lag] for i in range(len(seg2) - lag)) / n0
            if r > bv:
                bv, bl = r, lag
        if bv > 0.45 and bl > 0:
            f0s.append((sr // 2) / bl)
    f0s.sort()
    f0 = f0s[len(f0s) // 2] if f0s else 0.0

    def banda(lo, hi):
        r = subprocess.run(
            [FFMPEG, "-i", str(sw), "-af", f"highpass=f={lo},lowpass=f={hi},astats=metadata=1:reset=0", "-f", "null", "-"],
            capture_output=True, text=True,
        )
        m = re.search(r"RMS level dB:\s+(-?\d+\.\d+)", r.stderr)
        return float(m.group(1)) if m else -99.0

    return {"lufs": lufs, "f0": f0, "graves": banda(80, 280), "medios": banda(280, 2000), "agudos": banda(2000, 7500)}


def auditar_episodio(video_path: str, guardiao: str):
    vid = Path(video_path)
    tmp = Path("_tmp_audit") / vid.stem
    tmp.mkdir(parents=True, exist_ok=True)
    wav_orig = tmp / "audio.wav"
    mp3_orig = tmp / "audio.mp3"

    print(f"=== AUDITORIA INTEGRAL DE ELENCO E ÁUDIO: {vid.name} ===", flush=True)
    subprocess.run([FFMPEG, "-y", "-i", str(vid), "-vn", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(wav_orig)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run([FFMPEG, "-y", "-i", str(vid), "-vn", "-c:a", "libmp3lame", "-b:a", "128k", str(mp3_orig)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    c = genai.Client(api_key=carregar_chave_env())
    f = c.files.upload(file=str(mp3_orig))
    while getattr(f.state, "name", str(f.state)) == "PROCESSING":
        time.sleep(1)
        f = c.files.get(name=f.name)

    prompt = (
        f"Ouça TODO o áudio deste episódio em PT-BR (personagens esperados pela Bíblia: Narradora=feminina calma, "
        f"Apoêna=MENINO de 9 anos, Barão Cinza=homem vilão cômico, {guardiao}=guardião do episódio).\n"
        "Retorne APENAS um JSON válido (uma lista de objetos) listando TODAS as falas em ordem cronológica, sem pular nenhuma:\n"
        '[{"inicio": "MM:SS", "fim": "MM:SS", "personagem": "Narradora|Apoêna|Barão Cinza|' + guardiao + '|Outro", '
        '"voz_ouvida": "descrição curta do gênero/idade/timbre REAL ouvido (ex: menino agudo, feminina calma, homem grave, feminina diferente)", '
        '"alerta": "OK ou descrição curta se a voz destoar do personagem ou das falas anteriores dele", '
        '"texto": "transcrição exata"}]'
    )
    try:
        inter = c.interactions.create(
            model="gemini-3.5-flash-lite",
            input=[{"type": "audio", "uri": f.uri}, {"type": "text", "text": prompt}],
        )
        raw_txt = inter.output_text.strip()
    finally:
        try:
            c.files.delete(name=f.name)
        except Exception:
            pass

    # Extrair bloco JSON
    m = re.search(r"\[.*\]", raw_txt, re.S)
    if not m:
        print("Não foi possível parsear JSON. Saída bruta:\n", raw_txt)
        return
    falas = json.loads(m.group(0))

    print(f"\n{'#':>2} | {'Tempo':<13} | {'Personagem':<12} | {'LUFS':>5} | {'F0':>5} | {'Grav':>5} | {'Voz Ouvida':<24} | {'Alerta / Texto'}")
    print("-" * 125)
    for i, item in enumerate(falas, 1):
        t0 = mmss_para_seg(item["inicio"])
        t1 = mmss_para_seg(item["fim"])
        med = medir_trecho_ffmpeg(wav_orig, t0, t1, tmp, i)
        alerta = item.get("alerta", "OK")
        tag = f"[!] {alerta} | " if alerta and alerta.upper() != "OK" else ""
        txt = item.get("texto", "")[:65]
        print(
            f"{i:>2} | {item['inicio']}-{item['fim']:<5} | {item['personagem']:<12} | {med['lufs']:>5} | "
            f"{med['f0']:>3.0f}Hz | {med['graves']:>5.1f} | {item.get('voz_ouvida', '')[:24]:<24} | {tag}{txt}",
            flush=True,
        )


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Uso: python auditar_elenco_audio.py <video.mp4> <NomeGuardiao>")
        sys.exit(1)
    auditar_episodio(sys.argv[1], sys.argv[2])
