# -*- coding: utf-8 -*-
"""EVO MOTION ENGINE · Audio System
Presets de mezcla (cadenas FFmpeg reutilizables) y sintetizadores de SFX de UI
para sincronizar con los pasos de demostración. Reutiliza el sintetizador base
de v3_data (música/whoosh/boom) cuando está disponible.
"""
import math
import os
import sys

import numpy as np

_here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_here, ".."))

SR = 44100


# ---------------------------------------------------------- sintetizadores UI
def ui_click(sr=SR, gain=0.30):
    """Clic de interfaz seco (paso de demo)."""
    n = int(0.05 * sr)
    t = np.arange(n) / sr
    env = np.exp(-t * 90)
    s = (np.sin(2 * np.pi * 1850 * t) * 0.6 +
         np.sin(2 * np.pi * 950 * t) * 0.4) * env
    return s * gain


def ui_ok(sr=SR, gain=0.28):
    """Confirmación breve de dos tonos (check/resultado)."""
    n = int(0.16 * sr)
    t = np.arange(n) / sr
    s = np.zeros(n)
    a = int(0.07 * sr)
    t1 = t[:a]
    s[:a] = np.sin(2 * np.pi * 740 * t1) * np.exp(-t1 * 24)
    t2 = t[a:]
    s[a:] = np.sin(2 * np.pi * 1108 * t2) * np.exp(-t2 * 18)
    return s * gain


def ui_tick(sr=SR, gain=0.20):
    """Tick sutil de aparición (paneles/flechas)."""
    n = int(0.03 * sr)
    t = np.arange(n) / sr
    return np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 160) * gain


def events_to_wav(events, path, dur):
    """events: [(t, kind, gain)] → wav estéreo. kinds: click|ok|tick."""
    total = int(dur * SR)
    L = np.zeros(total)
    R = np.zeros(total)
    gens = {"click": ui_click, "ok": ui_ok, "tick": ui_tick}
    for t0, kind, g in events:
        fn = gens.get(kind, ui_click)
        s = fn(gain=g)
        i0 = int(t0 * SR)
        i1 = min(total, i0 + len(s))
        if i0 < 0 or i0 >= total:
            continue
        L[i0:i1] += s[:i1 - i0]
        R[i0:i1] += s[:i1 - i0]
    stereo = np.stack([L, R], axis=1)
    peak = np.abs(stereo).max() or 1.0
    if peak > 0.97:
        stereo *= 0.97 / peak
    import wave
    wf = wave.open(path, "wb")
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    wf.writeframes((stereo * 32767).astype("<i2").tobytes())
    wf.close()
    return path


# ---------------------------------------------------------- presets FFmpeg
# Cadena de mezcla V4: voz clara, música con duck, SFX suaves, loudnorm YouTube
MIX_CHAIN = (
    "[1:a]volume=-14dB,volume=2.4:enable='lt(t,1.35)',"
    "afade=t=in:st=0:d=0.7[m];"
    "[0:a]asplit=2[n1][n2];"
    "[m][n1]sidechaincompress=threshold=0.018:ratio=9:attack=8:release=420[duck];"
    "[2:a]volume=0.9[s];"
    "[duck][n2][s]amix=inputs=3:duration=first:normalize=0[mx];"
    "[mx]loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.97[aout]"
)

VIDEO_GRADE = "eq=contrast=1.05:saturation=1.13:brightness=0.004"


def sfx_schedule(cut_centers, trick_starts, ui_events=None, intro_whoosh=True):
    """Planificador de eventos V4.
    - whoosh en cada corte (transición, motivo)
    - boom solo en trucos clave (1, 5, 8) — no en todos
    - ui_events: [(t_local_seg, kind, gain)] convertidos a tiempo global por el caller
    """
    events = []
    if intro_whoosh:
        events.append((0.05, "whoosh", 0.28, 99))
    for k, c in enumerate(cut_centers):
        events.append((max(0.0, c - 0.40), "whoosh", 0.30, 10 + k))
    for i in (1, 5, 9):            # trucos 1, 5 y 8 (índices en starts)
        if i < len(trick_starts):
            events.append((trick_starts[i] + 0.5, "boom", 0.35, 50 + i))
    if ui_events:
        events.extend(ui_events)
    return events


if __name__ == "__main__":
    out = os.path.join(_here, "..", "v4", "preview_ui.wav")
    events_to_wav([(0.1, "click", 0.3), (0.4, "ok", 0.3), (0.7, "tick", 0.2)],
                  out, 1.0)
    print("audio OK →", out)
