#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Renderer V3: Ken Burns + gráficos animados (chart seq) + frases kinetic + end card + mux."""
import subprocess, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v3_data as D
import build_slides_v3 as S3
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
SLIDES = os.path.join(BASE, "slides_v3")
FX = os.path.join(BASE, "v3")
SUB = os.path.join(FX, "subclips")
SEG = os.path.join(FX, "segments")
os.makedirs(SUB, exist_ok=True); os.makedirs(SEG, exist_ok=True)

FF = D.ff_bin()
duration = D.duration
PAD = 0.6

def run(cmd, tag):
    print(f"[{tag}] {' '.join(cmd[1:5])} ...", flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-4000:]); raise SystemExit(f"falló {tag}")

seg_durs, seg_av = [], []
logo = os.path.join(FX, "logo_av.mp4")
assert os.path.exists(logo), "falta logo_av.mp4"
seg_av.append(logo); seg_durs.append(2.0)
print("logo segment ok (2.0s)", flush=True)

motion_idx = 0
for seg_idx, (slides, audio, astart, adur, name) in enumerate(D.SEGMENTS):
    full = duration(os.path.join(D.AUDIO, audio))
    if adur is None:
        adur = full - astart
    seg_dur = adur + PAD
    seg_durs.append(seg_dur)
    sub_dur = seg_dur / len(slides)
    frames = max(30, int(round(sub_dur * 30)))
    sub_files = []
    for si, sl in enumerate(slides):
        out = os.path.join(SUB, f"{name}_s{si}.mp4")
        sub_files.append(out)
        if os.path.exists(out) and os.path.getsize(out) > 10_000:
            continue
        if motion_idx % 2 == 0:
            z = f"1+0.10*on/{frames}"
        else:
            z = f"1.10-0.10*on/{frames}"
        motion_idx += 1
        # ¿subclip con gráfico animado?
        chart = None
        if name == "seg05_t05" and si == 3:
            chart = ("gpu", 0.5)
        if name == "seg07_t07" and si == 3:
            chart = ("storage", 0.5)
        if chart is None:
            vf = (f"scale=2560:1440,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
                  f":d={frames}:s=1920x1080:fps=30,format=yuv420p")
            run([FF, "-y", "-i", os.path.join(SLIDES, sl), "-vf", vf, "-t", f"{sub_dur:.3f}",
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-r", "30", out],
                f"sub {name} s{si}")
        else:
            kind, delay = chart
            seq = os.path.join(FX, "chartseq", kind, "f%03d.png")
            ox, oy = (S3.GPU_REGION if kind == "gpu" else S3.STORAGE_REGION)[:2]
            fc = (f"[0:v]fps=30[bg];"
                  f"[1:v]fps=30[cs];"
                  f"[bg][cs]overlay=x={ox}:y={oy}:enable='gte(t,{delay})':eof_action=repeat[c0];"
                  f"[c0]scale=2560:1440,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
                  f":d=1:s=1920x1080:fps=30,format=yuv420p[v]")
            cmd = [FF, "-y", "-loop", "1", "-framerate", "30", "-t", f"{sub_dur:.3f}",
                   "-i", os.path.join(SLIDES, sl),
                   "-framerate", "30", "-i", seq,
                   "-filter_complex", fc, "-map", "[v]", "-t", f"{sub_dur:.3f}",
                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-r", "30", out]
            run(cmd, f"chart {name} s{si}")
    # concat subclips
    seg_v = os.path.join(SEG, name + "_v.mp4")
    if not (os.path.exists(seg_v) and os.path.getsize(seg_v) > 10_000):
        lst = os.path.join(SEG, name + "_list.txt")
        with open(lst, "w") as f:
            for sf in sub_files:
                f.write(f"file '{sf}'\n")
        run([FF, "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", seg_v], f"concat {name}")
    # ---- overlays: frases kinetic + end card ----
    overlays = []
    for pi, p in enumerate(D.PHRASES):
        if p["seg"] != seg_idx:
            continue
        st = D.phrase_start(p, seg_dur)
        png = os.path.join(FX, "phrases", f"p{pi:02d}.png")
        overlays.append(dict(png=png, start=st, dur=p["dur"],
                             pos=p.get("pos", D.DEFAULT_POS), fade_in=0.12, fade_out=0.18))
    if name == "seg11_outro":
        st_e = max(0.0, adur - 9.0)
        overlays.append(dict(png=os.path.join(FX, "endcard.png"), start=st_e,
                             dur=seg_dur - st_e + 0.2, pos=(0, 0), fade_in=0.5, fade_out=0.3))
    seg_src = seg_v
    if overlays:
        seg_o = os.path.join(SEG, name + "_vo.mp4")
        if not (os.path.exists(seg_o) and os.path.getsize(seg_o) > 10_000):
            inputs = [FF, "-y", "-i", seg_v]
            fc, prev = [], "[0:v]"
            for j, ov in enumerate(overlays):
                en = ov["start"] + ov["dur"]
                inputs += ["-loop", "1", "-framerate", "30", "-t", f"{en:.3f}", "-i", ov["png"]]
                w, h = Image.open(ov["png"]).size
                if ov["pos"] == (0, 0):   # overlay a pantalla completa
                    x, y = 0, 0
                else:
                    x = ov["pos"][0] - w // 2
                    y = ov["pos"][1] - h // 2
                fo = max(0.05, ov["dur"] - ov["fade_out"] - 0.02)
                fc.append(f"[{j+1}:v]format=rgba,fade=t=in:st={ov['start']:.3f}:d={ov['fade_in']}:alpha=1,"
                          f"fade=t=out:st={ov['start']+fo:.3f}:d={ov['fade_out']}:alpha=1[p{j}]")
                fc.append(f"{prev}[p{j}]overlay=x={x}:y={y}:"
                          f"enable='between(t,{ov['start']:.3f},{en:.3f})':eof_action=pass[v{j}]")
                prev = f"[v{j}]"
            fc.append(f"{prev}format=yuv420p[vout]")
            run(inputs + ["-filter_complex", ";".join(fc), "-map", "[vout]",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-r", "30",
                          "-t", f"{seg_dur:.3f}", seg_o], f"overlay {name}")
        seg_src = seg_o
    # mux audio
    seg_av_path = os.path.join(SEG, name + "_av.mp4")
    seg_av.append(seg_av_path)
    if os.path.exists(seg_av_path) and os.path.getsize(seg_av_path) > 10_000:
        print(f"[skip] {name}_av", flush=True)
        continue
    run([FF, "-y", "-i", seg_src, "-ss", f"{astart:.3f}", "-i", os.path.join(D.AUDIO, audio),
         "-filter_complex", f"[1:a]apad=pad_dur={PAD:.2f},aresample=44100,"
                            f"aformat=sample_fmts=fltp:channel_layouts=stereo[a]",
         "-map", "0:v", "-map", "[a]", "-t", f"{seg_dur:.3f}",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", seg_av_path], f"mux {name}")

print("SEG_DURS", [f"{d:.2f}" for d in seg_durs], flush=True)
with open(os.path.join(FX, "seg_durs.txt"), "w") as f:
    f.write("\n".join(f"{n}\t{d:.4f}" for n, d in zip(["logo"] + [s[4] for s in D.SEGMENTS], seg_durs)))
print("DONE V3 SEGMENTS", flush=True)
