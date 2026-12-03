#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pasada final V2 en 2 etapas livianas: 1) xfade, 2) grade + loudnorm."""
import subprocess, os, re, sys
BASE = os.path.dirname(os.path.abspath(__file__))
SEG = os.path.join(BASE, "v2", "segments")
FF = subprocess.check_output([sys.executable, "-c", "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"], text=True).strip()

def duration(path):
    out = subprocess.run([FF, "-hide_banner", "-i", path], capture_output=True, text=True).stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", out)
    h, mnt, s = m.groups()
    return int(h)*3600 + int(mnt)*60 + float(s)

names = ["seg00_hook","seg01_t01","seg02_t02","seg03_t03","seg04_t04","seg05_t05",
         "seg06_t06","seg07_t07","seg08_t08","seg09_t09","seg10_t10","seg11_outro"]
segs = [os.path.join(SEG, n + "_av.mp4") for n in names]
durs = [duration(p) for p in segs]
print("durs:", [f"{d:.2f}" for d in durs], flush=True)

T = 0.6
transitions = ["fade","slideleft","fadeblack","dissolve","slideright","slideup","fade","slideleft","dissolve","fadeblack","slideup"]
inputs = []
for p in segs: inputs += ["-i", p]
fc = ["[0:v][1:v]xfade=transition=fade:duration=0.6:offset=%.3f[vx1]" % (durs[0]-T),
      "[0:a][1:a]acrossfade=d=0.6:c1=tri:c2=tri[ax1]"]
cum = durs[0]
for k in range(1, 11):
    cum += durs[k]
    off = cum - T*(k+1)
    fc.append(f"[vx{k}][{k+1}:v]xfade=transition={transitions[k]}:duration=0.6:offset={off:.3f}[vx{k+1}]")
    fc.append(f"[ax{k}][{k+1}:a]acrossfade=d=0.6:c1=tri:c2=tri[ax{k+1}]")
inter = os.path.join(SEG, "final_xfade.mp4")
cmd = [FF, "-y", "-threads", "2"] + inputs + ["-filter_complex", ";".join(fc),
       "-map", "[vx11]", "-map", "[ax11]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
       "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", inter]
print("[pasada 1/2] xfade...", flush=True)
r = subprocess.run(cmd, capture_output=True, text=True)
print("rc=", r.returncode, flush=True)
if r.returncode != 0:
    print(r.stderr[-5000:]); raise SystemExit("falló pasada 1")
print("pasada1 ok, dur=", duration(inter), flush=True)

final = os.path.join(BASE, "10_TRUCOS_DE_WINDOWS_AAA_v2.mp4")
cmd2 = [FF, "-y", "-threads", "2", "-i", inter,
        "-vf", "eq=contrast=1.07:saturation=1.18:brightness=0.01,unsharp=5:5:0.6:5:5:0.0,vignette=PI/5,format=yuv420p",
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.95",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-c:a", "aac", "-b:a", "160k",
        "-movflags", "+faststart", final]
print("[pasada 2/2] grade + loudnorm...", flush=True)
r = subprocess.run(cmd2, capture_output=True, text=True)
print("rc=", r.returncode, flush=True)
if r.returncode != 0:
    print(r.stderr[-5000:]); raise SystemExit("falló pasada 2")
fd = duration(final)
print(f"FINAL V2 OK dur={fd:.1f}s ({int(fd//60)}:{int(fd%60):02d}) {os.path.getsize(final)/1e6:.1f} MB", flush=True)
starts, cur = [], 0.0
for i, d in enumerate(durs):
    starts.append(cur); cur += d - (T if i < len(durs)-1 else 0)
with open(os.path.join(BASE, "timeline_v2.txt"), "w") as f:
    for s_, d_, n in zip(starts, durs, names):
        f.write(f"{s_:.2f}\t{s_+d_:.2f}\t{n}\n")
        print(f"  {int(s_//60):02d}:{int(s_%60):02d} {n}", flush=True)
print("DONE", flush=True)
