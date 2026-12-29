#!/usr/bin/env python3
"""Stage A1 - Hindi voices.

1. Kokoro-82M (Apache-2.0) synthesises a short *reference* for every cast member,
   so no real person's voice is cloned.
2. Chatterbox Multilingual (MIT) performs each script line in that voice with a
   per-line emotion level ("ex" in script.json).
3. A Hindi wav2vec2 recogniser transcribes every take. The take closest to the
   script wins, and its character timings are saved for lip-sync.

usage: tts.py refs | speak [id-prefix] | align
"""
import json, os, re, sys, time
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = json.load(open(f"{HERE}/../production/script.json", encoding="utf-8"))
KOK = os.environ.get("KOKORO_DIR", "/opt/tlpc/models/kokoro")
WORK = os.environ.get("TLPC_WORK", "/opt/tlpc/work") + "/voice"
os.makedirs(WORK, exist_ok=True)

# style blends: every voice in the film is synthetic
CAST = {
    "narrator": ({"hm_psi": .55, "bm_george": .45}, .88, "यह कहानी उस रात की है, जब सब कुछ बदल गया। अंधेरे में कोई था, जो धीरे-धीरे पास आ रहा था।"),
    "aarav":    ({"hm_omega": 1.0}, 1.0, "मुझे समझ नहीं आ रहा कि ये सब क्या हो रहा है। मैं अपने कमरे में अकेला था, और तभी किसी ने मुझे बुलाया।"),
    "mother":   ({"hf_beta": 1.0}, .86, "बेटा, तुम ठीक तो हो ना? मैं हमेशा तुम्हारे साथ हूँ। तुम्हें किसी चीज़ से डरने की ज़रूरत नहीं है।"),
    "nurse":    ({"hf_alpha": 1.0}, 1.08, "जल्दी आइए, यहाँ कुछ हो रहा है! मरीज़ को देखिए, उनकी हालत बदल रही है।"),
    "doctor":   ({"hm_psi": .5, "am_michael": .5}, .95, "घबराइए मत, अब आप बिल्कुल सुरक्षित हैं। आपको थोड़ा आराम करना चाहिए, हम आपका ध्यान रखेंगे।"),
}
VOICE_OF = {"future": "aarav", "double": "aarav", "video": "aarav"}
lines = [l for p in SCRIPT["parts"] for l in p["lines"]]

def refs():
    import onnxruntime as ort, espeakng_loader
    from phonemizer.backend.espeak.wrapper import EspeakWrapper
    from phonemizer import phonemize
    VOCAB = json.load(open(f"{KOK}/tokenizer.json", encoding="utf-8"))["model"]["vocab"]
    EspeakWrapper.set_library(espeakng_loader.get_library_path())
    EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
    s = ort.InferenceSession(f"{KOK}/model.onnx", providers=["CPUExecutionProvider"])
    for who, (mix, speed, text) in CAST.items():
        ph = phonemize(text, "hi", backend="espeak", strip=True, preserve_punctuation=True, with_stress=True)
        ids = [VOCAB[c] for c in ph if c in VOCAB][:508]
        st = sum(np.fromfile(f"{KOK}/{v}.bin", np.float32).reshape(-1, 1, 256) * w for v, w in mix.items())
        a = s.run(None, {"input_ids": np.array([[0, *ids, 0]], np.int64), "style": st[len(ids)].astype(np.float32),
                         "speed": np.array([speed], np.float32)})[0].squeeze()
        sf.write(f"{WORK}/ref_{who}.wav", a, 24000)
        print(who, round(len(a) / 24000, 2), "s")

def speak(prefix="", takes=2):
    import torch
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    torch.set_num_threads(int(os.environ.get("THREADS", 4)))
    m = ChatterboxMultilingualTTS.from_pretrained("cpu")
    for l in lines:
        if not l["id"].startswith(tuple(prefix.split(","))): continue
        for k in (range(takes) if isinstance(takes, int) else takes):
            out = f"{WORK}/{l['id']}_t{k}.wav"
            if os.path.exists(out): continue
            t = time.time(); torch.manual_seed(100 + 17 * k)
            who = VOICE_OF.get(l["who"], l["who"])
            w = m.generate(l["say"], "hi", audio_prompt_path=f"{WORK}/ref_{who}.wav", exaggeration=l["ex"],
                           cfg_weight=.5 if l["ex"] < .7 else .35, temperature=.7)
            sf.write(out, w.squeeze().numpy(), m.sr)
            print(l["id"], k, round(w.shape[-1] / m.sr, 2), "s audio in", round(time.time() - t, 1), "s", flush=True)

if __name__ == "__main__":
    c = sys.argv[1]
    if c == "refs": refs()
    elif c == "speak": speak(sys.argv[2] if len(sys.argv) > 2 else "", [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else 2)
