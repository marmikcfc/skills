"""Synthesize lines in Marmik's voice: Qwen3-TTS 0.6B Base + contrast25 embedding patch, ICL clone from ref-b.wav, seed 42 per line.

Usage: python gen.py <worker_index> <worker_count>
Inputs in /work: lines.json, ref-b.wav, ref.txt, patch.safetensors. Output: /work/out/<id>.wav
"""
import hashlib, json, os, sys, time
import numpy as np, soundfile as sf, torch
from safetensors.torch import load_file
from qwen_tts import Qwen3TTSModel

W = "/work"
MODEL = "Qwen/Qwen3-TTS-12Hz-0.6B-Base"
REVISION = "5d83992436eae1d760afd27aff78a71d676296fc"
BASE_SHA = "733b4f6c4afcce1d4880e65691c3284046a5f01382398a3008d4bdfc7156d41d"
TENSOR = "talker.model.codec_embedding.weight"


def load():
    from huggingface_hub import snapshot_download
    path = snapshot_download(MODEL, revision=REVISION)
    tts = Qwen3TTSModel.from_pretrained(path, device_map="cuda:0", dtype=torch.bfloat16)
    p = tts.model.get_parameter(TENSOR)
    got = hashlib.sha256(p.detach().cpu().contiguous().view(torch.int16).numpy().tobytes()).hexdigest()
    assert got == BASE_SHA, f"base tensor differs: {got}"
    delta = load_file(f"{W}/patch.safetensors")["delta"].to(p.device)
    with torch.no_grad():
        p.copy_((p.float() + delta).to(torch.bfloat16))
    return tts


def main(i, k):
    lines = json.load(open(f"{W}/lines.json"))[i::k]
    os.makedirs(f"{W}/out", exist_ok=True)
    tts = load()
    prompt = tts.create_voice_clone_prompt(ref_audio=f"{W}/ref-b.wav", ref_text=open(f"{W}/ref.txt").read().strip())
    for line in lines:
        out = f"{W}/out/{line['id']}.wav"
        if os.path.exists(out):
            continue
        t = time.time()
        torch.manual_seed(42); np.random.seed(42)
        wavs, sr = tts.generate_voice_clone(text=line["text"], language="English", voice_clone_prompt=prompt)
        audio = wavs[0]
        peak = float(np.max(np.abs(audio))) or 1.0
        if peak > 0.99:
            audio = audio * (0.99 / peak)
        sf.write(out + ".tmp.wav", audio, sr)
        os.replace(out + ".tmp.wav", out)
        print(json.dumps({"id": line["id"], "sec": round(len(audio) / sr, 2), "took": round(time.time() - t, 2)}), flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))
