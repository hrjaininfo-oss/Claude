"""Lay the screenplay out in time from the real length of each recorded line -> timeline.json"""
import json, math
from story import SHOTS
FPS = 24
ls = json.load(open("lipsync.json")); out = []; T = 0
for s in SHOTS:
    t = s.get("pre", 0); L = []
    for i, (who, text, gap, en) in enumerate(s.get("lines", [])):
        k = f'{s["id"]}_{i}'; d = ls[k]["dur"]; L.append(dict(key=k, who=who, a=round(t, 3), b=round(t + d, 3), text=text, en=en, vis=ls[k]["vis"])); t += d + gap
    n = math.ceil((s.get("dur") or t + s["post"]) * FPS)
    out.append(dict(id=s["id"], start=T / FPS, frames=n, d=n / FPS, l=L)); T += n
json.dump(out, open("timeline.json", "w"), ensure_ascii=False)
def ts(x): return f"{int(x//3600):02}:{int(x//60%60):02}:{int(x%60):02},{int(x%1*1000):03}"
for lang, f in (("text", "subtitles_hi.srt"), ("en", "subtitles_en.srt")):
    ls_ = [(s["start"] + l["a"], s["start"] + l["b"], l[lang]) for s in out for l in s["l"]]
    open(f, "w").write("".join(f"{i+1}\n{ts(a)} --> {ts(b+.25)}\n{x}\n\n" for i, (a, b, x) in enumerate(ls_)))
print("total", T / FPS, "s", T, "frames"); print([(s["id"], round(s["start"], 1), round(s["d"], 1)) for s in out])
