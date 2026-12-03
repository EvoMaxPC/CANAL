#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ensamble FINAL V4 — arquitectura probada V3 adaptada a cortes duros:
1) mux de voz por beat (slice exacto del MP3 de ranura), concat de 46
segmentos + logo EVO, 2) ASS/SRT por pausas reales en línea RAW, sfx,
música con duck, 2-pass lento → 10_TRUCOS_DE_WINDOWS_EVOLABS_v4.mp4
"""
import os
import subprocess
import sys
import wave

import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
import v3_data as D
import build_video_v4 as V4

FF = D.ff_bin()
duration = D.duration
FX3 = os.path.join(BASE, "v3")
FX4 = os.path.join(BASE, "v4")
SEGAV = os.path.join(FX4, "seg_av")
os.makedirs(SEGAV, exist_ok=True)

FINAL = os.path.join(BASE, "10_TRUCOS_DE_WINDOWS_EVOLABS_v4.mp4")
LOGO = os.path.join(FX3, "logo_av.mp4")
MUSIC = os.path.join(FX3, "music.wav")
ASS_PATH = os.path.join(FX4, "subs_v4.ass")
SRT_PATH = os.path.join(BASE, "subtitulos_v4.srt")

if os.path.exists(FINAL):
    os.replace(FINAL, FINAL + ".bak-v4prev")

RAW = [2.0 + sum(D.ADUR[:i]) for i in range(12)]   # inicio de ranura i (RAW)
VDUR_TOTAL = 2.0 + sum(D.ADUR)


def run(cmd, tag):
    print(f"[{tag}] {' '.join(cmd[1:6])} ...", flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=BASE)
    if r.returncode != 0:
        print(r.stderr[-5000:])
        raise SystemExit(f"falló {tag}")
    return r


# ================= 1) mux voz por beat → seg_av =================
def slot_for_seg(i):
    """(mp3, astart_slot, offset_en_ranura, dur) para el subclip i."""
    if i < 3:                                   # hook
        _, mp3, astart, _, _ = D.SEGMENTS[0]
        off = sum(V4.SEG_DURS[:i])
        return mp3, astart, off, V4.SEG_DURS[i]
    if i >= 43:                                 # outro (3 beats)
        _, mp3, astart, _, _ = D.SEGMENTS[11]
        j = i - 43
        off = sum(V4.SEG_DURS[43:43 + j])
        return mp3, astart, off, V4.SEG_DURS[i]
    k = (i - 3) // 4 + 1                        # ranura del truco (1..10)
    b = (i - 3) % 4
    _, mp3, astart, _, _ = D.SEGMENTS[k]
    off = sum(V4.SEG_DURS[3 + 4 * (k - 1):3 + 4 * (k - 1) + b])
    return mp3, astart, off, V4.SEG_DURS[i]


for i in range(46):
    mp3, astart, off, dur = slot_for_seg(i)
    out = os.path.join(SEGAV, f"seg_{i:02d}.mp4")
    if os.path.exists(out) and os.path.getsize(out) > 30_000:
        continue
    run([FF, "-y", "-loglevel", "error",
         "-i", os.path.join(V4.SEGDIR, f"seg_{i:02d}.mp4"),
         "-ss", f"{astart + off:.3f}", "-t", f"{dur + 0.02:.3f}",
         "-i", os.path.join(D.AUDIO, mp3),
         "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-shortest", out],
        f"mux {i:02d}")
print("mux 46 segs ok", flush=True)

# ================= 2) concat 46 + logo EVO =================
body = os.path.join(FX4, "_body.mp4")
cmd = [FF, "-y", "-threads", "2"]
for i in range(46):
    cmd += ["-i", os.path.join(SEGAV, f"seg_{i:02d}.mp4")]
fc = "".join(f"[{i}:v][{i}:a]" for i in range(46))
fc += f"concat=n=46:v=1:a=1[v][a]"
cmd += ["-filter_complex", fc, "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-c:a", "aac", "-b:a", "192k", body]
run(cmd, "concat 46")

inter = os.path.join(FX4, "_inter.mp4")
cmd = [FF, "-y", "-threads", "2", "-i", LOGO, "-i", body,
       "-filter_complex", "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]",
       "-map", "[v]", "-map", "[a]",
       "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
       "-c:a", "aac", "-b:a", "192k", inter]
run(cmd, "logo + body")
vdur = duration(inter)
print(f"intermedio: {vdur:.2f}s (esperado {VDUR_TOTAL:.2f})", flush=True)

# ================= 3) ASS/SRT por pausas reales (línea RAW) =================
def ass_time(t):
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def _srt_time(t):
    ms = int(round(max(0.0, t) * 1000))
    return (f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:"
            f"{ms // 1000 % 60:02d},{ms % 1000:03d}")


PUNCT = (".", "!", "?", "…", ";", ":")
_pause_cache = {}


def seg_pauses(i):
    if i in _pause_cache:
        return _pause_cache[i]
    runs = []
    try:
        _, mp3, astart, _, _ = D.SEGMENTS[i]
        adur_i = D.ADUR[i]
        out = f"/tmp/_pause_v4_{i}.wav"
        subprocess.run([FF, "-y", "-loglevel", "error", "-ss",
                        f"{astart:.3f}", "-t", f"{adur_i + 0.05:.3f}",
                        "-i", os.path.join(D.AUDIO, mp3),
                        "-ac", "1", "-ar", "16000", out], check=True)
        wf = wave.open(out)
        x = np.frombuffer(wf.readframes(wf.getnframes()),
                          dtype="<i2").astype(np.float64)
        wf.close()
        hop = 160
        n = len(x) // hop
        rms = np.sqrt(np.array(
            [(x[k * hop:(k + 1) * hop] ** 2).mean() for k in range(n)]))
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
        print(f"  [subs] pausas seg {i}: {e}", flush=True)
    _pause_cache[i] = runs
    return runs


if not (os.path.exists(ASS_PATH) and os.path.getsize(ASS_PATH) > 10_000):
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
        bounds = [0.0]
        for c, ch in enumerate(chunks):
            bounds.append(D.ADUR[i] if c == len(chunks) - 1
                          else spans[chunks[c][-1]][1])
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
        final_spans = [None] * len(words)
        for c, ch in enumerate(chunks):
            b0, b1 = bounds[c], bounds[c + 1]
            wsum = sum(weights[k] for k in ch)
            tt = b0
            for k in ch:
                dt = (b1 - b0) * weights[k] / wsum
                final_spans[k] = (tt, tt + dt)
                tt += dt
        base = RAW[i]                     # ranura i en línea RAW
        for c, ch in enumerate(chunks):
            for k in ch:
                ws, we = final_spans[k]
                prefix = " ".join(words[ch[0]:k])
                cs = max(1, int(round((we - ws) * 100)))
                txt = (prefix + " " if prefix else "") + "{\\kf%d}%s" % (cs,
                                                                        words[k])
                lines.append(f"Dialogue: 0,{ass_time(base + ws)},"
                             f"{ass_time(base + we)},Sub,,0,0,0,,{txt}")
                n_dialog += 1
            srt_rows.append((base + final_spans[ch[0]][0],
                             base + final_spans[ch[-1]][1],
                             " ".join(words[k] for k in ch)))
    with open(ASS_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    with open(SRT_PATH, "w", encoding="utf-8") as f:
        for n, (a, b, txt) in enumerate(srt_rows, 1):
            f.write(f"{n}\n{_srt_time(a)} --> {_srt_time(b)}\n{txt}\n\n")
    print(f"subs: {n_dialog} diálogos | {len(srt_rows)} cues", flush=True)

# ================= 4) SFX en línea RAW (misma síntesis V3) =================
sfx_path = os.path.join(FX4, "sfx.wav")
if not (os.path.exists(sfx_path) and os.path.getsize(sfx_path) > 100_000):
    TRANSITIONS = ["fade", "slideleft", "dissolve", "smoothup", "slideright",
                   "circleopen", "slideleft", "dissolve", "fadeblack",
                   "fadewhite", "smoothleft", "fade"]
    joints = [RAW[0]] + RAW[1:]            # logo|hook + inicios de ranura
    events = [(0.05, "whoosh", 0.28, 99)]
    for k in range(12):
        tr = TRANSITIONS[k]
        g = 0.42 if tr == "fadewhite" else (0.38 if tr == "fadeblack"
                                            else 0.30)
        events.append((max(0.0, joints[k] - 0.10), "whoosh", g, 10 + k))
    for k in range(1, 11):                 # boom al inicio de t01..t10
        events.append((RAW[k] + 0.5, "boom", 0.35, 50 + k))
    D.synth_sfx(sfx_path, events, VDUR_TOTAL)
print("sfx ok", flush=True)

# ================= 5) pasada 2: subs + grade + duck + 2-pass =================
vf = (f"subtitles={ASS_PATH},"
      "eq=contrast=1.05:saturation=1.13:brightness=0.004,format=yuv420p")
af = ("[1:a]volume=-14dB,volume=2.4:enable='lt(t,1.35)',"
      "afade=t=in:st=0:d=0.7[m];"
      "[0:a]asplit=2[n1][n2];"
      "[m][n1]sidechaincompress=threshold=0.018:ratio=9:attack=8:"
      "release=420[duck];"
      "[2:a]volume=1.0[s];"
      "[duck][n2][s]amix=inputs=3:duration=first:normalize=0[mx];"
      "[mx]loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.97[aout]")
log = os.path.join(FX4, "x264pass")
cmd1 = [FF, "-y", "-threads", "2", "-i", inter,
        "-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]", "-an",
        "-c:v", "libx264", "-preset", "slow", "-b:v", "1250k",
        "-pass", "1", "-passlogfile", log, "-f", "null", "-"]
run(cmd1, "pasada2a (análisis)")

cmd2 = [FF, "-y", "-threads", "2", "-i", inter,
        "-t", f"{vdur:.3f}", "-i", MUSIC,
        "-t", f"{vdur:.3f}", "-i", sfx_path,
        "-filter_complex", f"[0:v]{vf}[v];{af}",
        "-map", "[v]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "slow", "-b:v", "1250k",
        "-pass", "2", "-passlogfile", log,
        "-c:a", "aac", "-b:a", "128k", "-t", f"{vdur:.3f}",
        "-movflags", "+faststart", FINAL]
run(cmd2, "pasada2b (final)")

# ================= timeline =================
with open(os.path.join(BASE, "timeline_v4.txt"), "w") as f:
    f.write("0.00\t2.00\tlogo EVO\n")
    for i in range(12):
        name = ["hook", "t01", "t02", "t03", "t04", "t05", "t06", "t07",
                "t08", "t09", "t10", "outro"][i]
        f.write(f"{RAW[i]:.2f}\t{RAW[i] + D.ADUR[i]:.2f}\t{name}\n")

fd = duration(FINAL)
mb = os.path.getsize(FINAL) / 1e6
print(f"FINAL V4: {fd:.1f}s ({int(fd // 60)}:{int(fd % 60):02d}) "
      f"{mb:.1f} MB", flush=True)
assert mb < 100, f"supera 100MB: {mb}"
print("DONE FINAL V4", flush=True)
