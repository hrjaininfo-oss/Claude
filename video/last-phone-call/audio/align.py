#!/usr/bin/env python3
"""Stage A2 - pick the best take of every line, force-align it to the script and derive visemes.

A Hindi CTC recogniser gives per-frame character probabilities. Viterbi alignment of the known text
gives a time for every character; Devanagari characters map to mouth shapes sampled at 60 Hz.
usage: align.py [ids...]   ->  out/work/lines.json + clean wavs
"""
import json, os, sys, re, unicodedata
import numpy as np, soundfile as sf, torch, librosa
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = f"{HERE}/.."; VO = os.environ.get("TLPC_WORK", "/opt/tlpc/work") + "/voice3"; OUT = f"{ROOT}/assets/voice"; os.makedirs(OUT, exist_ok=True)
SCRIPT = json.load(open(f"{ROOT}/production/script.json", encoding="utf-8")); MID = "theainerd/Wav2Vec2-large-xlsr-hindi"
torch.set_num_threads(int(os.environ.get("THREADS", 2))); proc = Wav2Vec2Processor.from_pretrained(MID); net = Wav2Vec2ForCTC.from_pretrained(MID).eval(); VOC = proc.tokenizer.get_vocab(); BL = proc.tokenizer.pad_token_id; BAR = VOC.get("|")
norm = lambda s: re.sub(r"\s+", " ", re.sub(r"[^\u0900-\u097F ]", " ", unicodedata.normalize("NFC", s).replace("़", ""))).strip()
def cer(a, b):
    a, b = a.replace(" ", ""), b.replace(" ", ""); d = np.arange(len(b) + 1)
    for i, x in enumerate(a, 1):
        p = d.copy(); d[0] = i
        for j, y in enumerate(b, 1): d[j] = min(p[j] + 1, d[j - 1] + 1, p[j - 1] + (x != y))
    return d[-1] / max(len(a), 1)
def calm(y, sr, txt, who):
    """ease hurried lines to an unhurried pace (pitch and formants kept): easier to follow on a phone speaker"""
    import subprocess; cps = len(txt.replace(" ", "")) / (len(y) / sr); goal = 9.2 if who == "narrator" else 9.8; goal = min(goal, 7.5) if len(y) / sr < 1.2 else goal; t = max(.80 if len(y) / sr < 1.2 else .86, goal / cps)
    if t > .985: return y
    q = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-af", f"rubberband=tempo={t:.4f}:formant=preserved:pitchq=quality:transients=smooth", "-f", "f32le", "-"], input=y.astype(np.float32).tobytes(), capture_output=True, check=True).stdout; return np.frombuffer(q, np.float32).copy()
def logits(w):
    with torch.no_grad(): return torch.log_softmax(net(proc(w, sampling_rate=16000, return_tensors="pt").input_values).logits[0], -1).numpy()
def viterbi(lp, ids):
    st = [BL]; [st.extend([i, BL]) for i in ids]; T, S = len(lp), len(st); D = np.full((T, S), -1e9); B = np.zeros((T, S), int); D[0, 0] = lp[0, BL]; D[0, 1] = lp[0, st[1]]
    for t in range(1, T):
        for s in range(S):
            c = [D[t - 1, s]] + ([D[t - 1, s - 1]] if s else []) + ([D[t - 1, s - 2]] if s > 1 and st[s] != BL and st[s] != st[s - 2] else []); k = int(np.argmax(c)); D[t, s] = c[k] + lp[t, st[s]]; B[t, s] = s - k
    s = S - 1 if D[-1, S - 1] > D[-1, S - 2] else S - 2; path = [s]
    for t in range(T - 1, 0, -1): s = B[t, s]; path.append(s)
    path = np.array(path[::-1]); return [(np.where(path == 2 * i + 1)[0][0], np.where(path == 2 * i + 1)[0][-1] + 1) if (path == 2 * i + 1).any() else None for i in range(len(ids))]
# [open, round, wide, press, teeth]
V = {}; [V.update({c: v for c in cs}) for cs, v in [("आाॉ", (1, 0, .15, 0, 0)), ("अ", (.55, 0, .1, 0, 0)), ("इईिी", (.22, 0, .9, 0, .2)), ("एेऐै", (.5, 0, .65, 0, 0)), ("उऊुू", (.18, 1, 0, 0, 0)), ("ओोऔौ", (.5, .8, 0, 0, 0)), ("पफबभम", (0, .05, 0, 1, 0)), ("व", (.1, .45, 0, .2, .6)), ("सशषजचछझ", (.12, .1, .45, 0, .9)), ("तथदधनलर", (.25, 0, .2, 0, .4)), ("टठडढण", (.28, .1, .1, 0, .2)), ("कखगघह", (.38, 0, .1, 0, 0)), ("य", (.2, 0, .7, 0, .1)), ("ंँ", (.3, 0, .1, 0, 0))]]
CONS = set("कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसह"); SIGN = set("ािीुूेैोौ्ृॉ")
def visemes(txt, seg, sec, y, sr):
    n = int(sec * 60) + 1; K = [(0, (0, 0, 0, 0, 0))]
    for i, (c, s) in enumerate(zip(txt, seg)):
        if s is None: continue
        a, b = s[0] * .02, s[1] * .02
        if c in V: K.append(((a + b) / 2, V[c]))
        if c in CONS and (i + 1 >= len(txt) or txt[i + 1] not in SIGN) and i + 1 < len(txt) and txt[i + 1] != " ": nx = next((q for q in seg[i + 1:] if q), None); K.append(((b + (nx[0] * .02 if nx else b + .08)) / 2 + .01, V["अ"]))
    K = sorted(K, key=lambda k: k[0]); t = np.arange(n) / 60; tm = np.array([k[0] for k in K]); vals = np.array([k[1] for k in K], float); out = np.zeros((n, 5)); w = np.zeros(n)
    for q, v in zip(tm, vals): g = np.exp(-((t - q) / .045) ** 2) + 1e-6; out += g[:, None] * v; w += g
    out /= w[:, None]; rms = librosa.feature.rms(y=y, frame_length=1024, hop_length=sr // 60)[0][:n]; rms = np.pad(rms, (0, n - len(rms))); e = np.clip(rms / (np.percentile(rms, 92) + 1e-6), 0, 1.2) ** .6; e = np.convolve(e, np.hanning(5) / np.hanning(5).sum(), "same"); g = np.clip(e * 1.4, 0, 1)
    out[:, 0] *= .25 + .85 * e; out *= g[:, None] ** .6; out[:, 3] *= .5 + .5 * (e < .9); return np.round(out, 3), np.round(e * (g > .12), 3)
JUDGE = {}      # optional second opinion per take: {id_tK: [character error, confidence]}
if os.path.exists(f"{VO}/judge.json"): JUDGE = json.load(open(f"{VO}/judge.json"))
res = json.load(open(f"{OUT}/lines.json")) if os.path.exists(f"{OUT}/lines.json") else {}
for l in [l for p in SCRIPT["parts"] for l in p["lines"]]:
    if len(sys.argv) > 1 and not any(l["id"].startswith(a) for a in sys.argv[1:]): continue
    txt = norm(l["say"]); best = None
    for k in range(8):
        f = f"{VO}/{l['id']}_t{k}.wav"
        if not os.path.exists(f): continue
        y, sr = sf.read(f, dtype="float32"); yt, ix = librosa.effects.trim(y, top_db=38, frame_length=1024, hop_length=256); a, b = max(0, ix[0] - int(.03 * sr)), min(len(y), ix[1] + int(.10 * sr)); y = y[a:b]; iv = librosa.effects.split(y, top_db=34, frame_length=1024, hop_length=256); mx = int(.62 * sr); y = np.concatenate([np.concatenate([y[p:q], y[q:(iv[i + 1][0] if i + 1 < len(iv) else len(y))] if i + 1 >= len(iv) or iv[i + 1][0] - q <= mx else np.concatenate([y[q:q + mx // 2], y[iv[i + 1][0] - mx // 2:iv[i + 1][0]]])]) for i, (p, q) in enumerate(iv)])
        w = librosa.resample(y, orig_sr=sr, target_sr=16000); w = (w - w.mean()) / (w.std() + 1e-6); lp = logits(w); hyp = norm(proc.batch_decode(lp.argmax(-1)[None])[0]); c = cer(txt, hyp); cps = len(txt) / (len(y) / sr); pen = c + max(0, cps - 17) * .03 + max(0, 6.5 - cps) * .06; j = JUDGE.get(f"{l['id']}_t{k}", [0, 0]); pen += 2 * j[0] - .5 * j[1]
        if best is None or pen < best[0]: best = (pen, c, k, y, sr, lp, hyp)
    if best is None: continue
    pen, c, k, y, sr, lp, hyp = best; y = calm(y, sr, txt, l["who"]); w = librosa.resample(y, orig_sr=sr, target_sr=16000); lp = logits((w - w.mean()) / (w.std() + 1e-6)); ids = [(i, VOC[ch] if ch != " " else BAR) for i, ch in enumerate(txt) if (ch == " " and BAR is not None) or ch in VOC]; al = viterbi(lp, [q for _, q in ids]); seg = [None] * len(txt)
    for (i, _), s in zip(ids, al): seg[i] = s
    y = y / (np.abs(y).max() + 1e-6) * .9; fd = int(.012 * sr); y[:fd] *= np.linspace(0, 1, fd); y[-fd * 4:] *= np.linspace(1, 0, fd * 4); sf.write(f"{OUT}/{l['id']}.wav", y, sr); vis, env = visemes(txt, seg, len(y) / sr, y, sr)
    res[l["id"]] = dict(dur=round(len(y) / sr, 3), take=k, cer=round(float(c), 3), vis=vis.tolist(), env=env.tolist()); print(l["id"], "take", k, "cer %.2f" % c, "%.1fs" % (len(y) / sr), hyp, flush=True); json.dump(res, open(f"{OUT}/lines.json", "w"))
