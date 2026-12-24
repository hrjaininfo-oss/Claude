#!/usr/bin/env python3
"""Hindi voiceover + phoneme-accurate lip-sync for one scene.

    python3 tools/voice.py test-scene

Reads   scenes/<id>/scene.json (dialogue) and scenes/voices.json (one voice per character)
Writes  public/audio/<id>/<line>.wav  and  scenes/<id>/lipsync.json

The Kokoro model predicts how long every phoneme lasts but the published ONNX file hides
that number. We expose it as an extra output once, so mouth shapes follow the real speech.
"""
import json, os, sys, urllib.request
import numpy as np, soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = os.path.join(ROOT, ".models")
URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
SR = 24000


def load_model():
    os.makedirs(MODELS, exist_ok=True)
    for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
        p = os.path.join(MODELS, f)
        if not os.path.exists(p):
            print("Downloading", f)
            urllib.request.urlretrieve(URL + f, p + ".part"); os.replace(p + ".part", p)
    timed = os.path.join(MODELS, "kokoro-timed.onnx")
    if not os.path.exists(timed):
        import onnx
        from onnx import helper, TensorProto
        m = onnx.load(os.path.join(MODELS, "kokoro-v1.0.onnx"))
        m.graph.node.append(helper.make_node("Cast", ["/encoder/Clip_output_0"], ["duration"], to=TensorProto.INT64))
        m.graph.output.append(helper.make_tensor_value_info("duration", TensorProto.INT64, None))
        onnx.save(m, timed)
    from kokoro_onnx import Kokoro
    k = Kokoro(timed, os.path.join(MODELS, "voices-v1.0.bin"))
    assert k.has_timings
    return k


# IPA -> mouth shape. Letters match the mouth library in src/characters/mouth.ts
VISEME = {}
for shape, chars in {
    "M": "pbm", "F": "fvʋ", "A": "aɑɐʌæɒ", "E": "eɛəɜ", "I": "iɪjy", "O": "oɔ", "U": "uʊwɯ",
    "S": "szʃʒʂʐʧʤc", "L": "lnɳŋɲtdʈɖɾrɽðθ", "K": "kɡgxɣhɦq",
}.items():
    for c in chars: VISEME[c] = shape
MODIFIERS = set("ːʰʱˈˌ̃ʲ̪̩ˑ")


def visemes(timed, r):
    out = []
    for t in timed:
        ph, a, b = t.phoneme, t.start / r, t.end / r
        if ph in MODIFIERS:                       # length / aspiration marks extend the sound before them
            if out: out[-1][2] = b
            continue
        v = VISEME.get(ph, "X")
        if out and out[-1][0] == v: out[-1][2] = b
        else: out.append([v, a, b])
    return [[v, round(a, 3), round(b, 3)] for v, a, b in out]


def main(scene_id):
    d = os.path.join(ROOT, "scenes", scene_id)
    scene = json.load(open(os.path.join(d, "scene.json"), encoding="utf-8"))
    voices = json.load(open(os.path.join(ROOT, "scenes", "voices.json"), encoding="utf-8"))
    outdir = os.path.join(ROOT, "public", "audio", scene_id); os.makedirs(outdir, exist_ok=True)
    k, lips = load_model(), {}
    for line in scene["dialogue"]:
        p = {**voices[line["by"]], **line.get("voice", {})}
        r = 2 ** (p["pitch"] / 12)                # pitch shift by resampling; speed is pre-compensated
        a, _, timed = k.create_timed(line["text"], p["voice"], speed=min(2, max(.5, p["speed"] / r)), lang="hi",
                                     sentence_pause=0.05, clause_pause=0.03)
        n = int(len(a) / r)
        a = np.interp(np.arange(n) * r, np.arange(len(a)), a)
        a = a / max(1e-6, np.abs(a).max()) * 0.85 * p["gain"]
        sf.write(os.path.join(outdir, line["id"] + ".wav"), np.pad(a, (0, 1200)), SR, subtype="PCM_16")
        hop = SR // 48                            # loudness curve: louder speech opens the mouth wider
        env = np.sqrt(np.array([np.mean(a[i:i + hop * 2] ** 2) for i in range(0, n, hop)]))
        env = np.clip(env / (np.percentile(env, 92) + 1e-6), 0, 1.2)
        lips[line["id"]] = {"duration": round(n / SR, 3), "visemes": visemes(timed, r), "energy": [round(float(x), 2) for x in env]}
        print(f'{line["id"]} {line["by"]:9s} {line["at"]:5.2f} -> {line["at"] + n / SR:5.2f}s  {"".join(t.phoneme for t in timed)}')
    json.dump(lips, open(os.path.join(d, "lipsync.json"), "w"), indent=0)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "test-scene")
