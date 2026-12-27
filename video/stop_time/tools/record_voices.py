"""Record acted takes of the ten Hindi lines with open speech models (offline, CPU is enough).

1. AI4Bharat Indic-TTS (FastPitch + HiFi-GAN, native Hindi female and male speakers) reads two
   reference sentences straight from Devanagari. WORLD then shifts pitch and vocal-tract length
   to a boy, a little girl and the watch.
2. VoxCPM2 is conditioned on that native reference and performs every line, several takes each.
   Without the native reference its Hindi has a foreign accent, so do not skip step 1.
Pick the best takes by ear or with a speech recogniser and save them as voice_takes/d1..d10.flac.

usage: python tools/record_voices.py VOXCPM2_DIR REF_DIR OUT_DIR
       REF_DIR holds ref_boy.wav, ref_girl.wav and ref_watch.wav (each reads REF_TEXT)
needs: pip install voxcpm "torch==2.8.0" "torchaudio==2.8.0" soundfile
       and for shape(): pip install pyworld "setuptools<81"
"""
import os
import sys
import numpy as np
import soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from stoptime.script import LINES

REF_TEXT = "पूरी दुनिया थम गई। सिर्फ़ मैं चल सकता हूँ! असली ताकत दुनिया को रोकने में नहीं, किसी की ज़िंदगी बचाने में है।"
# speaker: (Indic-TTS voice, pitch, vocal tract, intonation) used to build the references
REFERENCES = {"boy": ("female", 1.15, 1.10, 1.25), "girl": ("female", 1.32, 1.17, 1.25), "watch": ("male", .82, .90, 1.)}
WHO = {"d7": "watch", "d9": "girl"}
STYLE = dict(d1="amazed, delighted child", d2="shocked, confused child", d3="amazed, excited child", d4="triumphant, shouting with joy", d5="shouting in alarm", d6="screaming desperately",
             d7="deep, slow, ominous", d8="whispering, sad but determined", d9="relieved, crying happily little girl", d10="calm, gentle, heartfelt, slow")


def shape(a, sr, pitch, formant, expr=1., speed=1.):
    """pitch: f0 ratio, formant: vocal-tract shortening, expr: intonation range, speed: tempo."""
    import pyworld as pw
    a = np.asarray(a, float); f0, t = pw.harvest(a, sr, f0_floor=70, f0_ceil=500); sp = pw.cheaptrick(a, f0, t, sr); ap = pw.d4c(a, f0, t, sr); v = f0 > 0; m = np.exp(np.log(f0[v]).mean())
    g = np.where(v, m * pitch * (np.maximum(f0, 1) / m) ** expr, 0); n = sp.shape[1]; k = np.minimum(np.arange(n) / formant, n - 1); w = lambda M: np.array([np.interp(k, np.arange(n), r) for r in M])
    return pw.synthesize(g, np.exp(w(np.log(sp))).copy(order="C"), w(ap).copy(order="C"), sr, frame_period=5 / speed)


def main(model, refs, out, seeds=(1, 2, 3)):
    import torch
    from voxcpm import VoxCPM
    os.makedirs(out, exist_ok=True); m = VoxCPM(model, enable_denoiser=False, optimize=False, device="cpu")
    for sd in seeds:
        for mode in "hs":                                    # h: continue the native speaker, s: clone + acting note
            for k, _, _, hi, _ in LINES:
                w = f"{refs}/ref_{WHO.get(k, 'boy')}.wav"; torch.manual_seed(sd * 10 + ord(mode)); kw = dict(prompt_wav_path=w, prompt_text=REF_TEXT) if mode == "h" else {}
                a = m.generate(text=(f"({STYLE[k]})" if mode == "s" else "") + hi, reference_wav_path=w, cfg_value=2., inference_timesteps=10, max_len=130, retry_badcase=False, **kw)
                sf.write(f"{out}/{k}_{mode}{sd}.wav", a, m.tts_model.sample_rate)


if __name__ == "__main__": main(*sys.argv[1:4])
