"""Cut every shot in src/edl.json to its own graded 1080x1920 clip (with handles for transitions)."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = json.load(open(f"{ROOT}/src/edl.json"))
OUT = f"{ROOT}/public/clips"; os.makedirs(OUT, exist_ok=True)
LOOK = {
    "garden": "eq=contrast=1.07:saturation=1.08:gamma=1.05,colorbalance=rm=.02:bm=-.02:bs=.02",
    "room":   "eq=contrast=1.09:saturation=1.10:gamma=0.97,colorbalance=rs=-.01:bs=.03:rh=.015:bh=-.02",
    "dance":  "eq=contrast=1.08:saturation=1.07:gamma=1.01,colorbalance=bs=.03:rh=.01:bh=-.015",
    "reel":   "eq=contrast=1.05:saturation=1.04,colorbalance=bs=.02",
}
def one(s):
    sp, h = s.get("speed", 1), E["handle"]
    dur = (s["to"] - s["from"]) * E["beat"]
    pre = min(h, s["in"] / sp)
    a, L = s["in"] - pre * sp, (pre + dur + h) * sp
    f = []
    if s.get("wide"): f += ["crop=1215:720", "scale=1080:640:flags=lanczos"]
    elif s.get("pan"):
        x0, x1 = s["pan"]
        f += ["scale=-2:1440:flags=lanczos",  # upscale first so the pan moves in sub-pixel steps
              f"crop=810:1440:'2*({x0}+({x1}-{x0})*min(1,t/{L:.3f}))':0", "scale=1080:1920:flags=lanczos"]
    if sp > 1: f += [f"tmix=frames={round(sp)}", f"setpts=PTS/{sp}"]
    if sp < 1: f += [f"setpts=PTS/{sp}", "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1"]
    if not s.get("wide") and not s.get("pan"): f += ["scale=1080:1920:flags=lanczos"]
    f += ["fps=30", "cas=0.45", LOOK[s["look"]], "tpad=stop_mode=clone:stop_duration=0.5", "format=yuv420p"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "1", "-ss", f"{a:.3f}", "-t", f"{L:.3f}",
        "-i", f"{ROOT}/work/{s['src']}.mp4", "-an", "-vf", ",".join(f), "-c:v", "libx264", "-preset", "veryfast",
        "-crf", "13", "-g", "10", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        f"{OUT}/{s['id']}.mp4"], check=True)
only = set(sys.argv[1:])
with ThreadPoolExecutor(4) as ex: list(ex.map(one, [s for s in E["shots"] if not only or s["id"] in only]))
