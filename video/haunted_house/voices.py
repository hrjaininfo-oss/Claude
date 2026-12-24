"""Record every line with the Kokoro neural voice model (Apache-2.0) and derive phoneme-accurate lip-sync.

The model's internal per-phoneme durations are exposed as an extra graph output, so each mouth shape
starts and ends exactly with the sound that is being spoken.
Needs: KOKORO_DIR (sherpa-onnx kokoro-multi-lang-v1_0 bundle), espeak-ng.  Output: build/lines/*.wav + lipsync.json
"""
import os, sys, json, numpy as np, soundfile as sf, onnx, onnxruntime as ort
from scipy.signal import resample_poly
from scipy.ndimage import gaussian_filter1d
from fractions import Fraction
from misaki.espeak import EspeakG2P
from story import SHOTS, VOICES
M = os.environ["KOKORO_DIR"]; SR = 24000; FPS = 24
tok = {}
for l in open(f"{M}/tokens.txt", encoding="utf8"):
    s, i = l.rstrip("\n").rsplit(" ", 1); tok[s or " "] = int(i)
styles = np.fromfile(f"{M}/voices.bin", np.float32).reshape(-1, 510, 1, 256)

# viseme targets: (open, wide, round, teeth)
def viseme(p):
    if p in "pbm": return (0, .1, 0, 0)
    if p in "fvʋ": return (.12, .15, .1, 1)
    if p in "aɑɐ": return (1, .25, 0, 0)
    if p in "ʌəæɜ": return (.62, .25, 0, 0)
    if p in "eɛ": return (.55, .8, 0, .3)
    if p in "iɪj": return (.32, 1, 0, .6)
    if p in "oɔ": return (.65, 0, .85, 0)
    if p in "uʊw": return (.34, 0, 1, 0)
    if p in "szʃʒʤʧɕ": return (.16, .6, 0, 1)
    if p in "tdʈɖnɳlɾɽrʂðθ": return (.26, .4, 0, .5)
    if p in "kɡgŋxɣhɦ": return (.36, .3, 0, .1)
    if p in " .,!?;:—…": return (0, 0, 0, 0)
    return None   # stress/length/nasal marks extend the previous sound

def main():
    m = onnx.load(f"{M}/model.onnx")
    m.graph.output.append(onnx.helper.make_tensor_value_info("/Clip_output_0", onnx.TensorProto.FLOAT, None))
    so = ort.SessionOptions(); so.intra_op_num_threads = 4
    S = ort.InferenceSession(m.SerializeToString(), so)
    g2p = EspeakG2P(language="hi"); os.makedirs("build/lines", exist_ok=True)
    only = set(sys.argv[1:]); out = {}
    if os.path.exists("lipsync.json"): out = json.load(open("lipsync.json"))
    for s in SHOTS:
        for i, (who, text, *_ ) in enumerate(s.get("lines", [])):
            key = f'{s["id"]}_{i}'
            if only and key not in only: continue
            sid, speed, pitch = VOICES[who]
            ph = g2p(text.replace("।", "."))
            ph = ph[0] if isinstance(ph, tuple) else ph
            miss = {c for c in ph if c not in tok}
            if miss: print("  unknown phonemes", miss)
            ph = [c for c in ph if c in tok]; ids = [0] + [tok[c] for c in ph] + [0]
            a, _, dur = S.run(None, {"tokens": np.array([ids], np.int64), "style": styles[sid, len(ph)],
                                     "speed": np.array([speed / pitch], np.float32)})
            x = a.ravel(); dur = dur.ravel(); f = Fraction(1 / pitch).limit_denominator(60)
            t = np.concatenate([[0], np.cumsum(dur)]) / dur.sum() * len(x) / SR / pitch
            x = resample_poly(x, f.numerator, f.denominator)
            on = np.where(np.abs(x) > .012)[0]; a0 = max(0, on[0] - 500); x = x[a0:on[-1] + 2500].copy(); t = t - a0 / SR
            x *= .9 / np.abs(x).max(); x[-1200:] *= np.linspace(1, 0, 1200)
            sf.write(f"build/lines/{key}.wav", x, SR)
            # viseme track at 10x frame rate, slight anticipation, coarticulation smoothing, then sampled per frame
            n = int(len(x) / SR * FPS * 10) + 10; tr = np.zeros((n, 4)); last = (0, 0, 0, 0)
            for j, c in enumerate(ph):
                v = viseme(c); v = last if v is None else v; last = v
                b, e = [int(max(0, (q - .03) * FPS * 10)) for q in (t[j + 1], t[j + 2])]
                tr[b:max(e, b + 1)] = v
            tr = gaussian_filter1d(tr, 4.0, axis=0, mode="constant")
            env = np.sqrt(np.convolve(x**2, np.ones(720) / 720, "same")); env /= np.percentile(env, 95)
            e = np.interp(np.arange(n) / FPS / 10, np.arange(len(x)) / SR, env)
            tr[:, 0] *= np.clip(.55 + .55 * e, 0, 1.15)
            out[key] = dict(dur=round(len(x) / SR, 3), who=who, vis=[[round(float(q), 2) for q in r] for r in tr[::10]])
            print(key, who, out[key]["dur"], "".join(ph))
    json.dump(out, open("lipsync.json", "w"))
if __name__ == "__main__": main()
