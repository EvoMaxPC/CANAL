#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Video V4 — EVO MOTION ENGINE: 46 subclips por beat (problema/explicación/
demo/resultado), cortos brief con cut_overlay en cada cambio de truco, badge
por capítulo, grade EVO. Plano fijo: sin Ken Burns.
"""
import json
import os
import re
import shutil
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)

from evo_motion_engine import brand as B
from evo_motion_engine import transitions as TR
import v4_scenes as SC
from v3_data import ADUR

FFMPEG = ("/usr/local/lib/python3.11/dist-packages/imageio_ffmpeg/"
          "binaries/ffmpeg-linux-x86_64-v9.0.2")
PY = sys.executable
SEGDIR = os.path.join(BASE, "v4", "seg_v4")
W, H = 1920, 1080
FPS = 30
os.makedirs(SEGDIR, exist_ok=True)


def _parse_srt(path):
    cues = []
    txt = open(path, encoding="utf-8").read()
    for block in re.split(r"\n\s*\n", txt.strip()):
        lines = [l for l in block.splitlines() if l.strip()]
        if len(lines) >= 3 and "-->" in lines[1]:
            s, e = [x.strip() for x in lines[1].split("-->")]
            def sec(t):
                h, m, rest = t.split(":")
                return int(h) * 3600 + int(m) * 60 + float(rest.replace(",", "."))
            cues.append((sec(s), sec(e), " ".join(lines[2:])))
    return cues


def _clamp_beats(durs, min_d=1.6):
    """Fusiona beats demasiado cortos en el vecino y reajusta el último."""
    out = list(durs)
    for i in range(len(out) - 1):
        if out[i] < min_d:
            out[i + 1] += out[i] - min_d
            out[i] = min_d
    if out[-1] < min_d:
        out[-2] += out[-1] - min_d
        out[-1] = min_d
    s = sum(out)
    out[-1] = round(out[-1] + (sum(ADUR) * 0 + 0), 3)
    return out


def trick_beats(total, t0, cues):
    """Beats derivados del audio real: 'Ajustes:' inicia la demostración;
    el último 'Listo' abre el resultado. Problema ≈22% del pre-demo."""
    pre = [(s, e, t) for (s, e, t) in cues if s >= t0 - 0.25]
    demo_rel = None
    res_rel = None
    for (s, e, t) in pre:
        if demo_rel is None and re.search(r"\bajustes\b", t, re.I):
            demo_rel = s - t0
        if re.search(r"\blisto\b", t, re.I):
            cand = s - t0
            if cand > (demo_rel or 0):
                res_rel = cand
    if demo_rel is None or demo_rel < 3.0:
        demo_rel = total * 0.42
    demo_rel = min(demo_rel, total * 0.72)
    if res_rel is None or res_rel <= demo_rel + 2.0:
        res_rel = min(total - 5.0, demo_rel + total * 0.33)
    prob = max(2.5, demo_rel * 0.22)
    if res_rel > total - 3.0:
        res_rel = total - 3.0
    durs = [prob, demo_rel - prob, res_rel - demo_rel, total - res_rel]
    return [round(x, 3) for x in durs]


def _raw_cues(cues):
    """El SRT V3 vive en la línea V3 (xfade -0.6s por junta): lo devuelve a
    tiempo RAW de narración (+0.6s por junta ya pasada)."""
    durs_seq = [2.0] + list(ADUR)
    starts_v3 = [0.0]
    for i in range(len(durs_seq) - 1):
        starts_v3.append(starts_v3[-1] + durs_seq[i] - 0.6)

    def to_raw(t):
        slot = 0
        for i in range(1, len(starts_v3)):
            if starts_v3[i] <= t + 1e-6:
                slot = i - 1
        return t + 0.6 * (slot + 1)

    return [(to_raw(s), to_raw(e), txt) for (s, e, txt) in cues]


def build_plan():
    cues = _raw_cues(_parse_srt(os.path.join(BASE, "subtitulos_v3.srt")))
    segs, durs, cuts = [], [], {}
    # hook (3 beats iguales)
    a = round(ADUR[0] * 0.34, 3)
    b = round(ADUR[0] * 0.33, 3)
    hook_d = [a, b, round(ADUR[0] - a - b, 3)]
    for i, slug in enumerate(("hook_b1", "hook_b2", "hook_b3")):
        segs.append(("t", slug))
        durs.append(hook_d[i])
    # trucos 1..10 — beats del SRT; corte brief al inicio de cada truco
    cut_kinds = ["bars", "diagonal", "grid", "iris"]
    t_cursor = 0.0
    for k, t in enumerate(SC.TRICKS):
        total = ADUR[k + 1]
        cuts[len(segs)] = cut_kinds[k % 4]
        d4 = trick_beats(total, t_cursor, cues)
        t_cursor += total
        for bi in range(4):
            segs.append(("t", f"{t['slug']}_b{bi+1}"))
            durs.append(d4[bi])
    # outro (3 beats)
    cuts[len(segs)] = "iris"
    a = round(ADUR[-1] * 0.33, 3)
    b = round(ADUR[-1] * 0.33, 3)
    out_d = [a, b, round(ADUR[-1] - a - b, 3)]
    for i, slug in enumerate(("outro_b1", "outro_b2", "outro_b3")):
        segs.append(("t", slug))
        durs.append(out_d[i])
    # normaliza: suma por truco exacta == ADUR
    idx = 3
    for k in range(10):
        sl = sum(durs[idx:idx + 4])
        durs[idx + 3] = round(durs[idx + 3] + (ADUR[k + 1] - sl), 3)
        idx += 4
    return segs, durs, cuts


SEGMENTS, SEG_DURS, CUTS = build_plan()
SEG_SLUGS = [s for _, s in SEGMENTS]


def badge_for(slug):
    if slug.startswith("t") and "_b" in slug:
        n = int(slug[1:3])
        return (n, len(SC.TRICKS))
    return None


def iter_frames(slug, sub_dur):
    """Genera frames uno a uno (streaming: sin acumular GB en RAM)."""
    n = max(1, int(round(sub_dur * FPS)))
    base = Image.open(os.path.join(BASE, "v4", "slides_v4", slug + ".png"))
    if base.size != (W, H):
        base = base.resize((W, H))
    base = base.convert("RGBA")
    bd = badge_for(slug)
    badge0 = B.chapter_badge(*bd) if bd else None
    for i in range(n):
        f = base.copy()
        if badge0 is not None:
            badge = badge0
            if i < 8:                      # entrada suave del badge
                k = (i + 1) / 8.0
                badge = badge.copy()
                badge.putalpha(badge.getchannel("A").point(
                    lambda v, k=k: int(v * k)))
            f.alpha_composite(badge, (W - badge.size[0] - 40, 30))
        yield np.asarray(f.convert("RGB"), dtype=np.uint8)


def render_seg(i):
    t, slug = SEGMENTS[i]
    sub_dur = SEG_DURS[i]
    out = os.path.join(SEGDIR, f"seg_{i:02d}.mp4")
    if os.path.exists(out) and os.path.getsize(out) > 30_000:
        return out
    tmp = os.path.join(SEGDIR, f"_tmp_{i:02d}.avi")
    vw = cv2.VideoWriter(tmp, cv2.VideoWriter_fourcc(*"MJPG"), FPS, (W, H))
    for f in iter_frames(slug, sub_dur):
        vw.write(cv2.cvtColor(f, cv2.COLOR_RGB2BGR))
    vw.release()
    subprocess.run([FFMPEG, "-y", "-i", tmp,
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                    "-pix_fmt", "yuv420p", out],
                   check=True, capture_output=True)
    os.remove(tmp)
    return out


def main():
    outs = []
    for i in range(len(SEGMENTS)):
        outs.append(render_seg(i))
        if i % 10 == 0:
            print("SEG", i, flush=True)
    # cortos brief (cut_overlay) al inicio de cada truco/outro
    for i, kind in CUTS.items():
        frames = TR.cut_overlay(kind, size=(W, H), n=6)
        tmp = os.path.join(SEGDIR, f"_cut_{i:02d}.avi")
        vw = cv2.VideoWriter(tmp, cv2.VideoWriter_fourcc(*"MJPG"), FPS, (W, H))
        for f in frames:
            rgb = f.convert("RGB") if hasattr(f, "convert") else f
            vw.write(cv2.cvtColor(np.asarray(rgb), cv2.COLOR_RGB2BGR))
        vw.release()
        seg = os.path.join(SEGDIR, f"seg_{i:02d}.mp4")
        overlaid = os.path.join(SEGDIR, f"seg_{i:02d}_c.mp4")
        subprocess.run([FFMPEG, "-y", "-i", seg, "-i", tmp,
                        "-filter_complex",
                        "[1:v]format=rgba[ov];"
                        "[0:v][ov]overlay=0:0:enable='between(t,0,0.2)'[v]",
                        "-map", "[v]", "-c:v", "libx264", "-preset",
                        "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
                        overlaid],
                       check=True, capture_output=True)
        os.replace(overlaid, seg)
    with open(os.path.join(BASE, "v4", "seg_meta.json"), "w") as f:
        json.dump(dict(segments=SEGMENTS, durs=SEG_DURS,
                       cuts={str(k): v for k, v in CUTS.items()}), f)
    print("SEG_DURS:", [f"{d:.2f}" for d in SEG_DURS])
    print("total:", round(sum(SEG_DURS), 2), "s =", len(SEGMENTS), "segmentos")
    print("DONE V4 SEGMENTS")


if __name__ == "__main__":
    main()
