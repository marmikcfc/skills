# Owner voice on RunPod

The person's lines are spoken in the owner's cloned voice. The voice is made on a short-lived RunPod GPU pod, and the pod is deleted after the run.

## Model

- `Qwen/Qwen3-TTS-12Hz-0.6B-Base`, revision `5d83992436eae1d760afd27aff78a71d676296fc`. Install it with `pip install -q qwen-tts==0.1.1`.
- Patch: `~/voice-weight-lab/patches/acoustic-qwen/qwen-acoustic-contrast25.safetensors`. This is the "25% edit" the owner chose. It is an F32 `delta` [3072,1024] on `talker.model.codec_embedding.weight`, applied as `p.copy_((p.float()+delta).to(torch.bfloat16))`. `scripts/tts_gen.py` checks the base tensor's sha256 before it patches.
- Reference audio: `~/bysicle-demos/replies/me/ref-b.wav` (17 s, mono, 24 kHz). Its transcript is `.text` in `~/voice-weight-lab/manifests/qwen-reference.json`.
- Every line uses seed 42 and `language="English"`. The output is peak-normalised to 0.99.

## Lines file

`lines.json` is `[{"id": "<key>-<n>", "text": "..."}]`. Before you voice the lines:
- Spell out initialisms with hyphens: C-J-S, L-L-Ms, A-D-E.
- Spell out numbers.
- Remove stage directions. A line that is only a stage direction gets `silent: true`, and you do not voice it.

## Pod

The API is GraphQL at `https://api.runpod.io/graphql`. The key is `RUNPOD_API_KEY` in `~/canvas-mac/.env`.

1. Make a key pair: `ssh-keygen -t ed25519 -f rp/key -N ''`.
2. Start the pod with `podFindAndDeployOnDemand`:
   `{cloudType:"ALL", gpuCount:1, gpuTypeId:$G, name:"qwen-voice-<date>", imageName:"runpod/pytorch:2.4.0-py3.11-cuda12.4.1-devel-ubuntu22.04", containerDiskInGb:40, volumeInGb:0, ports:"22/tcp", startSsh:true, env:[{key:"PUBLIC_KEY", value:"<rp/key.pub>"}]}`.
   - Try the GPUs in this order: RTX A6000, RTX 3090, RTX A4500, A40, L40S, A100-SXM4-80GB, H100 80GB.
   - Put the cheap cards first. Do not put L4 first: it is slow.
   - `SUPPLY_CONSTRAINT` means that GPU is sold out. Try the next one.
3. Poll `pod.runtime.ports` until privatePort 22 shows `isIpPublic`. The pod takes about 5 minutes to boot.
4. Copy the inputs: `scp lines.json ref-b.wav ref.txt patch.safetensors tts_gen.py root@<ip>:/work/`.
5. Run 8 workers, each on its own share of the lines:
   `pip install -q qwen-tts==0.1.1 && for i in 0 1 2 3 4 5 6 7; do python gen.py $i 8 & done; wait`.
6. Copy back the results: `scp 'root@<ip>:/work/out/*.wav' <voice dir>/`.
7. Delete the pod with `podTerminate(input:{podId})`.
   - Put the delete in a shell `trap ... EXIT`, so the pod is deleted even if the run fails.
   - Then check that `myself{pods}` is empty.

If scp hangs on a weak connection:
- Copy the files over ssh one at a time.
- Then delete the pod.

## Cost and time

| Run | GPU | Lines | Time | Cost |
|---|---|---|---|---|
| First run | A6000 ($0.33/hr) | 194 | about 8 min | about $0.16 |
| Rewrite | A100 | 201 | 15–20 min | about $0.40 |
| Intros | L4 | 40 | 16 min | a few cents |
