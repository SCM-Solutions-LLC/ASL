"""Records each script line as one flowing passage in the male narrator voice. Cached per line and seed.
.venv-qwen/bin/python kit_src/sunken-ship-survivor/voice.py <cache dir> <seed> [line numbers]"""
import os, sys
os.environ["HF_HUB_DISABLE_XET"] = "1"
import numpy as np, torch
from pathlib import Path
from huggingface_hub import snapshot_download
from qwen_tts import Qwen3TTSModel
out, seed = Path(sys.argv[1]), int(sys.argv[2]); out.mkdir(exist_ok=True, parents=True)
lines = Path("script/sunken-ship-survivor.txt").read_text().split("\n---\n")[0].strip().split("\n")
pick = [int(x) for x in sys.argv[3:]] or range(len(lines))
V = "public/vo/voice/huhnestly-narrator-male"
SAY = {"Okene": "Oh Kenneh"}  # spoken form only: three syllables
torch.set_num_threads(4)
m = Qwen3TTSModel.from_pretrained(snapshot_download("Qwen/Qwen3-TTS-12Hz-1.7B-Base"), device_map="cpu", dtype=torch.float32)
p = m.create_voice_clone_prompt(ref_audio=V + ".wav", ref_text=Path(V + ".txt").read_text().strip(), x_vector_only_mode=False)
for i in pick:
    f = out / f"{i:02d}-s{seed}.npy"
    if f.exists(): continue
    say = lines[i]
    for a, b in SAY.items(): say = say.replace(a, b)
    torch.manual_seed(seed)
    w, sr = m.generate_voice_clone(text=say, language="English", voice_clone_prompt=p)
    np.save(f, np.asarray(w[0], dtype=np.float32)); print(i, sr, round(len(w[0]) / sr, 2), lines[i][:50], flush=True)
