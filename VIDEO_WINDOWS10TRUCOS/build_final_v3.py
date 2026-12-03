#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Final V3 en 2 pasadas: 1) xfade 13 segmentos + timeline, 2) sfx + subs ASS + música duck + encode lento."""
import os, sys, subprocess, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v3_data as D

BASE = os.path.dirname(os.path.abspath(__file__))
FX = os.path.join(BASE, "v3")
SEG = os.path.join(FX, "segments")
FF = D.ff_bin()
duration = D.duration

T = 0.6
TRANSITIONS = ["fade", "slideleft", "dissolve", "smoothup", "slideright", "circleopen",
               "slideleft", "dissolve", "fadeblack", "fadewhite", "smoothleft", "fade"]
NAMES = ["logo"] + D.SEG_NAMES
SEGS = [os.path.join(FX, "logo_av.mp4")] + [os.path.join(SEG, n + "_av.mp4") for n in D.SEG_NAMES]
FINAL = os.path.join(BASE, "10_TRUCOS_DE_WINDOWS_AAA_v3.mp4")

def run(cmd, tag):
    print(f"[{tag}] {' '.join(cmd[1:6])} ...", flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=BASE)
    if r.returncode != 0:
        print(r.stderr[-5000:]); raise SystemExit(f"falló {tag}")
    return r

# ================= PASADA 1: xfade en 2 etapas (memoria) =================
inter = os.path.join(SEG, "final_xfade_v3.mp4")
mainA = os.path.join(SEG, "main12.mp4")
if os.path.exists(inter) and os.path.getsize(inter) > 10_000_000:
    print("[skip] intermedio existe", flush=True)
else:
    durs = [duration(p) for p in SEGS]
    if os.path.exists(mainA) and os.path.getsize(mainA) > 10_000_000:
        print("[skip] main12 existe", flush=True)
    else:
        # etapa A: hook..outro (12 entradas, configuración probada en V2)
        segs12, d12 = SEGS[1:], durs[1:]
        inputs = []
        for p in segs12:
            inputs += ["-i", p]
        fc = ["[0:v][1:v]xfade=transition=%s:duration=%.2f:offset=%.3f[vx1]" %
              (TRANSITIONS[1], T, d12[0] - T),
              # audio: corte limpio (sin fade que se traga la primera palabra)
              "[0:a]atrim=0:%.3f,asetpts=PTS-STARTPTS[a0]" % (d12[0] - T),
              "[a0][1:a]concat=n=2:v=0:a=1[ax1]"]
        cum = d12[0]
        for j in range(1, 11):
            cum += d12[j]
            off = cum - T * (j + 1)
            fc.append(f"[vx{j}][{j+1}:v]xfade=transition={TRANSITIONS[j+1]}:duration={T}:offset={off:.3f}[vx{j+1}]")
            fc.append("[ax%d]atrim=0:%.3f,asetpts=PTS-STARTPTS[at%d]" % (j, cum - (j + 1) * T, j))
            fc.append("[at%d][%d:a]concat=n=2:v=0:a=1[ax%d]" % (j, j + 1, j + 1))
        cmd = [FF, "-y", "-threads", "2"] + inputs + [
            "-filter_complex", ";".join(fc), "-map", "[vx11]", "-map", "[ax11]",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", mainA]
        run(cmd, "etapaA xfade 12 segs")
    # etapa B: logo + main12
    cmd = [FF, "-y", "-threads", "2", "-i", SEGS[0], "-i", mainA,
           "-filter_complex",
           f"[0:v][1:v]xfade=transition={TRANSITIONS[0]}:duration={T}:offset={durs[0] - T:.3f}[vx];"
           f"[0:a]atrim=0:{durs[0] - T:.3f},asetpts=PTS-STARTPTS[a0];"
           f"[a0][1:a]concat=n=2:v=0:a=1[ax]",
           "-map", "[vx]", "-map", "[ax]",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
           "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", inter]
    run(cmd, "etapaB logo + main")

vdur = duration(inter)
print(f"intermedio: {vdur:.2f}s", flush=True)

# tiempos de segmento y cortes
durs = [duration(p) for p in SEGS]
starts, cur = [], 0.0
for i, d in enumerate(durs):
    starts.append(cur)
    cur += d - (T if i < 11 else 0)
centers = []
cum = 0.0
for k in range(12):
    cum += durs[k]
    off = cum - T * (k + 1)
    centers.append(off + T / 2)

# timeline
with open(os.path.join(BASE, "timeline_v3.txt"), "w") as f:
    for n, s, d in zip(NAMES, starts, durs):
        f.write(f"{s:.2f}\t{s + d:.2f}\t{n}\n")
        print(f"  {int(s // 60):02d}:{int(s % 60):02d} {n}", flush=True)

# ================= SFX =================
sfx_path = os.path.join(FX, "sfx.wav")
if not (os.path.exists(sfx_path) and os.path.getsize(sfx_path) > 100_000):
    events = [(0.05, "whoosh", 0.28, 99)]   # entrada suave de la intro
    for k in range(12):
        tr = TRANSITIONS[k]
        g = 0.42 if tr == "fadewhite" else (0.38 if tr == "fadeblack" else 0.30)
        events.append((max(0.0, centers[k] - 0.40), "whoosh", g, 10 + k))
    for i in range(2, 12):            # booms al inicio de cada truco (t01..t10)
        events.append((starts[i] + 0.5, "boom", 0.35, 50 + i))
    D.synth_sfx(sfx_path, events, vdur)

# ================= SUBS ASS (palabra a palabra, anclado a pausas reales) =================
def ass_time(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

def _srt_time(t):
    ms = int(round(max(0.0, t) * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"

PUNCT = (".", "!", "?", "…", ";", ":")
_pause_cache = {}

def seg_pauses(i):
    """Pausas reales (inicio, fin) en tiempo local del segmento i."""
    if i in _pause_cache:
        return _pause_cache[i]
    runs = []
    try:
        _, mp3, astart, _, _ = D.SEGMENTS[i]
        adur_i = D.ADUR[i]
        out = f"/tmp/_pause_{i}.wav"
        subprocess.run([FF, "-y", "-loglevel", "error", "-ss", f"{astart:.3f}",
                        "-t", f"{adur_i + 0.05:.3f}", "-i", os.path.join(D.AUDIO, mp3),
                        "-ac", "1", "-ar", "16000", out], check=True)
        wf = wave.open(out)
        x = np.frombuffer(wf.readframes(wf.getnframes()), dtype="<i2").astype(np.float64)
        wf.close()
        hop = 160
        n = len(x) // hop
        rms = np.sqrt(np.array([(x[k * hop:(k + 1) * hop] ** 2).mean() for k in range(n)]))
        thr = 0.07 * np.percentile(rms, 97)
        mask = rms < thr
        k = 0
        while k < n:
            if mask[k]:
                j = k
                while j < n and mask[j]:
                    j += 1
                if (j - k) * 10 >= 110:
                    t0, t1 = k * 0.01, j * 0.01
                    if t0 >= 0.15 and t1 <= adur_i - 0.05:
                        runs.append((t0, t1))
                k = j
            else:
                k += 1
    except Exception as e:
        print(f"  [subs] pausas seg {i} no disponibles: {e}", flush=True)
    _pause_cache[i] = runs
    return runs

ass_path = os.path.join(FX, "subs.ass")
if not (os.path.exists(ass_path) and os.path.getsize(ass_path) > 10_000):
    hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,DejaVu Sans,56,&H00FFFFFF,&H00EFA400,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,4,1,2,300,300,58,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [hdr]
    n_dialog = 0
    srt_rows = []
    for i in range(12):
        words = D.BLOCKS[i].split()
        weights = [len(w) + 1 for w in words]
        total = sum(weights)
        t = 0.0
        spans = []
        for w in weights:
            dt = D.ADUR[i] * w / total
            spans.append((t, t + dt))
            t += dt
        # chunks (mismo criterio que antes)
        chunks = []
        chunk = []
        for j, w in enumerate(words):
            chunk.append(j)
            cum_len = sum(len(words[m]) + 1 for m in chunk)
            if len(chunk) >= 6 or w.endswith(PUNCT) or cum_len >= 42:
                chunks.append(chunk)
                chunk = []
        if chunk:
            chunks.append(chunk)
        # fronteras propuestas → snap a fin de pausa real (±1.5s, 1 a 1, monótono)
        bounds = [0.0]
        for c, ch in enumerate(chunks):
            bounds.append(D.ADUR[i] if c == len(chunks) - 1 else spans[chunks[c][-1]][1])
        pauses = seg_pauses(i)
        used = set()
        for c in range(len(chunks) - 1):
            if not words[chunks[c][-1]].endswith(PUNCT):
                continue
            ct = bounds[c + 1]
            best = None
            for k, (p0, p1) in enumerate(pauses):
                if k in used or abs(p1 - ct) > 1.5:
                    continue
                if best is None or abs(p1 - ct) < abs(pauses[best][1] - ct):
                    best = k
            if best is not None and pauses[best][1] > bounds[c] + 0.05:
                used.add(best)
                bounds[c + 1] = pauses[best][1]
        for c in range(1, len(bounds)):
            if bounds[c] < bounds[c - 1] + 0.05:
                bounds[c] = bounds[c - 1] + 0.05
        bounds[-1] = D.ADUR[i]
        # palabras finales dentro de cada chunk
        final_spans = [None] * len(words)
        for c, ch in enumerate(chunks):
            b0, b1 = bounds[c], bounds[c + 1]
            wsum = sum(weights[k] for k in ch)
            tt = b0
            for k in ch:
                dt = (b1 - b0) * weights[k] / wsum
                final_spans[k] = (tt, tt + dt)
                tt += dt
        base = starts[i + 1]           # segmento i+1 (0=logo)
        for c, ch in enumerate(chunks):
            for k in ch:
                ws, we = final_spans[k]
                prefix = " ".join(words[ch[0]:k])
                cs = max(1, int(round((we - ws) * 100)))
                txt = (prefix + " " if prefix else "") + "{\\kf%d}%s" % (cs, words[k])
                lines.append(f"Dialogue: 0,{ass_time(base + ws)},{ass_time(base + we)},Sub,,0,0,0,,{txt}")
                n_dialog += 1
            srt_rows.append((base + final_spans[ch[0]][0], base + final_spans[ch[-1]][1],
                             " ".join(words[k] for k in ch)))
    with open(ass_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    srt_path = os.path.join(BASE, "subtitulos_v3.srt")
    with open(srt_path, "w", encoding="utf-8") as f:
        for n, (a, b, txt) in enumerate(srt_rows, 1):
            f.write(f"{n}\n{_srt_time(a)} --> {_srt_time(b)}\n{txt}\n\n")
    print(f"subs.ass: {n_dialog} diálogos | srt: {len(srt_rows)} cues", flush=True)

# ================= PASADA 2: subs + mix + encode lento =================
vf = (f"subtitles={ass_path},"
      "eq=contrast=1.05:saturation=1.13:brightness=0.004,format=yuv420p")
af = ("[1:a]volume=-14dB,volume=2.4:enable='lt(t,1.35)',afade=t=in:st=0:d=0.7[m];"
      "[0:a]asplit=2[n1][n2];"
      "[m][n1]sidechaincompress=threshold=0.018:ratio=9:attack=8:release=420[duck];"
      "[2:a]volume=1.0[s];"
      "[duck][n2][s]amix=inputs=3:duration=first:normalize=0[mx];"
      "[mx]loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.97[aout]")
log = os.path.join(FX, "x264pass")
cmd1 = [FF, "-y", "-threads", "2", "-i", inter,
        "-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]", "-an",
        "-c:v", "libx264", "-preset", "slow", "-b:v", "1250k",
        "-pass", "1", "-passlogfile", log, "-f", "null", "-"]
run(cmd1, "pasada2a (análisis)")

cmd2 = [FF, "-y", "-threads", "2", "-i", inter,
        "-t", f"{vdur:.3f}", "-i", os.path.join(FX, "music.wav"),
        "-t", f"{vdur:.3f}", "-i", sfx_path,
        "-filter_complex", f"[0:v]{vf}[v];{af}",
        "-map", "[v]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "slow", "-b:v", "1250k",
        "-pass", "2", "-passlogfile", log,
        "-c:a", "aac", "-b:a", "128k", "-t", f"{vdur:.3f}",
        "-movflags", "+faststart", FINAL]
run(cmd2, "pasada2b (final)")

fd = duration(FINAL)
mb = os.path.getsize(FINAL) / 1e6
print(f"FINAL V3: {fd:.1f}s ({int(fd // 60)}:{int(fd % 60):02d}) {mb:.1f} MB", flush=True)
assert mb < 100, f"supera 100MB: {mb}"
print("DONE FINAL V3", flush=True)
