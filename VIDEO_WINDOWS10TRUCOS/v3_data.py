#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Datos compartidos V3: narración, segmentos, frases kinetic, sintetización de audio."""
import os, re, subprocess, sys
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.join(BASE, "audio")
SR = 44100

def ff_bin():
    return subprocess.check_output(
        [sys.executable, "-c", "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"],
        text=True).strip()

def duration(path):
    out = subprocess.run([ff_bin(), "-hide_banner", "-i", path], capture_output=True, text=True).stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", out)
    h, mn, s = m.groups()
    return int(h) * 3600 + int(mn) * 60 + float(s)

def narration_blocks():
    raw = open(os.path.join(BASE, "subtitulos.srt"), encoding="utf-8").read()
    texts = []
    for b in re.split(r"\n\s*\n", raw.strip()):
        lines = b.strip().splitlines()
        texts.append(" ".join(lines[2:]).strip())
    assert len(texts) == 12, len(texts)
    return texts

BLOCKS = narration_blocks()

_AUDIO_FILES = ["01_hook.mp3", "02_t01_t02.mp3", "03_t03.mp3", "04_t04.mp3", "05_t05.mp3",
                "06_t06.mp3", "07_t07.mp3", "08_t08.mp3", "09_t09_t10.mp3", "10_outro.mp3"]
_D = [duration(os.path.join(AUDIO, f)) for f in _AUDIO_FILES]
_d02, _d09 = _D[1], _D[8]
# Cortes T1|T2 y T9|T10 validados por estructura acústica (pausas reales del TTS,
# encabezados "Truco N:" y sílabas/seg posibles) + duración ponderada con refs TTS.
_split1 = 36.39
_split9 = 51.86

# duración de narración por segmento (0..11 = hook, t01..t10, outro)
ADUR = [_D[0], _split1, _d02 - _split1, _D[2], _D[3], _D[4], _D[5], _D[6], _D[7],
        _split9, _d09 - _split9, _D[9]]

SEG_NAMES = ["seg00_hook", "seg01_t01", "seg02_t02", "seg03_t03", "seg04_t04", "seg05_t05",
             "seg06_t06", "seg07_t07", "seg08_t08", "seg09_t09", "seg10_t10", "seg11_outro"]

# (slides, archivo_audio, astart, adur|None, nombre) — mismo esquema que V2
SEGMENTS = [
    (["hook.png"], "01_hook.mp3", 0, None, "seg00_hook"),
    ([f"t01_s{i}.png" for i in range(1, 5)], "02_t01_t02.mp3", 0, _split1, "seg01_t01"),
    ([f"t02_s{i}.png" for i in range(1, 5)], "02_t01_t02.mp3", _split1, _d02 - _split1, "seg02_t02"),
    ([f"t03_s{i}.png" for i in range(1, 5)], "03_t03.mp3", 0, None, "seg03_t03"),
    ([f"t04_s{i}.png" for i in range(1, 5)], "04_t04.mp3", 0, None, "seg04_t04"),
    ([f"t05_s{i}.png" for i in range(1, 5)], "05_t05.mp3", 0, None, "seg05_t05"),
    ([f"t06_s{i}.png" for i in range(1, 5)], "06_t06.mp3", 0, None, "seg06_t06"),
    ([f"t07_s{i}.png" for i in range(1, 5)], "07_t07.mp3", 0, None, "seg07_t07"),
    ([f"t08_s{i}.png" for i in range(1, 5)], "08_t08.mp3", 0, None, "seg08_t08"),
    ([f"t09_s{i}.png" for i in range(1, 5)], "09_t09_t10.mp3", 0, _split9, "seg09_t09"),
    ([f"t10_s{i}.png" for i in range(1, 5)], "09_t09_t10.mp3", _split9, _d09 - _split9, "seg10_t10"),
    (["outro.png"], "10_outro.mp3", 0, None, "seg11_outro"),
]

# ---- frases kinetic (keyword = ancla en la narración para sincronizar) ----
DEFAULT_POS = (1403, 470)   # sobre el mockup derecho
HOOK_POS = (960, 655)
PHRASES = [
    dict(seg=0, text="TU PC VUELA",            kw="para que tu PC vuele",                  dur=3.0, pos=HOOK_POS),
    dict(seg=0, text="TRUCO 8 = SALVAVIDAS",   kw="te salvará la vida",                    dur=3.5, pos=HOOK_POS),
    dict(seg=1, text="VENTANAS AL INSTANTE",   kw="al instante",                           dur=3.0),
    dict(seg=2, text="ARRANQUE ULTRARRÁPIDO",  kw="arranque el doble",                     dur=3.0),
    dict(seg=3, text="CERO ANUNCIOS",          kw="Vamos a callarlo",                      dur=3.0),
    dict(seg=4, text="WINDOWS + V",            kw="Windows más V",                         dur=3.5),
    dict(seg=5, text="MENOS LATENCIA",         kw="reduce la latencia",                    dur=3.0),
    dict(seg=6, text="ADIÓS BLOATWARE",        kw="Desinstala sin miedo",                  dur=3.0),
    dict(seg=7, text="WINDOWS LO LIMPIA SOLO", kw="borre solo",                            dur=3.0),
    dict(seg=8, text="COMANDO SECRETO",        kw="comando secreto",                       dur=3.0),
    dict(seg=8, text="WIN + CTRL + SHIFT + B", kw="Windows más Control más Shift más B",   dur=4.0),
    dict(seg=9, text="DNS 1.1.1.1",            kw="uno punto uno punto uno punto uno",      dur=3.5),
    dict(seg=10, text="CIERRA EL GRIFO",       kw="cerrando el grifo",                     dur=3.0),
]

def phrase_start(p, seg_dur):
    """Inicio local (s) de la frase dentro de su segmento, anclado a la narración."""
    txt = BLOCKS[p["seg"]]
    idx = txt.find(p["kw"])
    if idx < 0:
        frac = 0.4
    else:
        frac = idx / max(1, len(txt))
    start = frac * ADUR[p["seg"]]
    return max(0.3, min(start, seg_dur - p["dur"] - 0.3))

# ---- sintetización de audio ----
def _lp(x, fc, sr=SR):
    """Low-pass gaussiano en FFT."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1.0 / sr)
    return np.fft.irfft(X * np.exp(-(f / fc) ** 2), n=len(x))

def whoosh(dur=0.9, seed=0, sr=SR):
    rng = np.random.default_rng(seed)
    n = int(dur * sr)
    noise = rng.standard_normal(n)
    lo, hi = _lp(noise, 700), _lp(noise, 4500)
    tt = np.linspace(0, 1, n, dtype=np.float64)
    sweep = np.sin(np.pi * tt)
    body = lo * (1 - sweep) + hi * sweep
    env = np.sin(np.pi * tt) ** 1.4
    out = body * env
    return out / (np.max(np.abs(out)) + 1e-9)

def boom(dur=0.7, seed=1, sr=SR):
    rng = np.random.default_rng(seed)
    t = np.arange(int(dur * sr)) / sr
    f = 55 * np.exp(-2.2 * t) + 28
    ph = 2 * np.pi * np.cumsum(f) / sr
    body = np.sin(ph) * np.exp(-4.5 * t)
    thump = _lp(rng.standard_normal(len(t)), 320) * np.exp(-16 * t) * 0.5
    out = body * 0.9 + thump
    return out / (np.max(np.abs(out)) + 1e-9)

def write_wav(path, data, sr=SR):
    """data: float array (mono) o (n,2) float32 -> int16 WAV."""
    import wave
    if data.ndim == 1:
        data = np.stack([data, data], axis=1)
    d = np.clip(data, -1.0, 1.0)
    pcm = (d * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(pcm.tobytes())

def synth_music(path, dur=540.0, sr=SR):
    """Pad ambiental tech-dark (progresión Am F C G ×2 octavas) + bajo + brillo."""
    if os.path.exists(path) and os.path.getsize(path) > 1_000_000:
        return
    n = int(dur * sr)
    L = np.zeros(n, dtype=np.float32)
    R = np.zeros(n, dtype=np.float32)
    # (pad: 3 frecuencias, bajo)
    chords = [
        (220.00, 261.63, 329.63, 110.00),   # Am
        (174.61, 220.00, 261.63,  87.31),   # F
        (261.63, 329.63, 392.00, 130.81),   # C
        (196.00, 246.94, 293.66,  98.00),   # G
    ]
    pos = 0.0
    ci = 0
    while pos < dur:
        ch = chords[ci % 4]
        ci += 1
        s0 = int(max(0.0, pos - 0.6) * sr)
        s1 = int(min(dur, pos + 5.2) * sr)
        if s1 <= s0:
            pos += 4.0
            continue
        t = np.arange(s1 - s0) / sr
        t_abs = pos + t
        # env: ataque 0.9s desde pos-0.6, release 1.2s hacia pos+5.2
        env = np.minimum(1.0, (t + 0.6) / 0.9) * np.minimum(1.0, (pos + 5.2 - t_abs) / 1.2)
        env = np.clip(env, 0.0, 1.0).astype(np.float32)
        for k, f in enumerate(ch[:3]):
            amp = (0.15, 0.11, 0.13)[k]
            ph0 = (k * 1.7 + ci * 0.9) % (2 * np.pi)
            sig = np.sin(2 * np.pi * f * t + ph0) + np.sin(2 * np.pi * (f + 0.45) * t + ph0 + 0.6)
            sig = (sig * amp * env).astype(np.float32)
            L[s0:s1] += sig
            sig2 = np.sin(2 * np.pi * f * t + ph0 + 1.3) + np.sin(2 * np.pi * (f - 0.45) * t + ph0 + 2.1)
            R[s0:s1] += (sig2 * amp * env).astype(np.float32)
        # bajo
        bass = np.sin(2 * np.pi * ch[3] * t + ci) * 0.20 * env
        L[s0:s1] += bass.astype(np.float32)
        R[s0:s1] += bass.astype(np.float32)
        # brillo tembloroso
        sp = np.sin(2 * np.pi * ch[2] * 2 * t) * 0.030 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.22 * t_abs))
        sp = sp * env
        L[s0:s1] += sp.astype(np.float32)
        R[s0:s1] += (sp * 0.8).astype(np.float32)
        pos += 4.0
    peak = max(np.max(np.abs(L)), np.max(np.abs(R)), 1e-9)
    scale = np.float32(0.55 / peak)
    write_wav(path, np.stack([L * scale, R * scale], axis=1), sr)
    print(f"music.wav ok ({os.path.getsize(path)/1e6:.1f} MB)", flush=True)

def synth_sfx(path, events, total_dur, sr=SR):
    """events: [(t, 'whoosh'|'boom', gain, seed)] -> WAV estéreo con todos los golpes."""
    n = int((total_dur + 2.0) * sr)
    mix = np.zeros(n, dtype=np.float64)
    for i, (tt, kind, gain, seed) in enumerate(events):
        w = whoosh(seed=seed) if kind == "whoosh" else boom(seed=seed)
        w = w * gain
        i0 = int(tt * sr)
        seg = w[: max(0, n - i0)]
        mix[i0:i0 + len(seg)] += seg
    mix = np.clip(mix, -1.0, 1.0)
    write_wav(path, mix.astype(np.float32), sr)
    print(f"sfx.wav ok: {len(events)} eventos", flush=True)
