# Local video: MiniMax H3 on the same PC

Optional GPU workload on the desk. Profile id `comfy`. Same idea as Ælfwyn: heavy local tools, Grok for JSON/workflow repair when the graph breaks.

Fictional characters only in this public write-up. No real-person face lock, no private workflows.

## Why it belongs next to Grok

Comfy graphs fail as missing nodes, wrong LoRA names, and VRAM limits. That is the same class of problem as Blender JSON: a long tool chain that should land on **Grok**, not a Lite model.

**Minimum box:** RTX 3060 12GB (INT8 weights, not bf16 text encoder). About 20GB on `D:` for Ref2VA + encoder + VAE + LoRAs. 16GB system RAM works for tiny clips only. Do not run the local 30B at the same time.

## Layout (template)

Weights live off the OS drive:

```
D:/H3_Models/
  diffusion_models/   # Ref2VA INT8 (and optional Image INT8)
  text_encoders/      # Qwen3-VL INT8 (no NVFP4 on a 12GB card)
  vae/
  loras/              # h3_character_swap_v1.5.safetensors
```

Point Comfy at that tree with `templates/extra_model_paths.yaml`.

## Nodes (names only)

- H3 Relay 2.0
- ComfyUI-VideoHelperSuite
- ComfyUI-Manager

Official swap graph: [H3-Character-Swap-Relay-V2.json](https://huggingface.co/akatz-ai/MiniMax-H3-Character-Swap-LoRA/blob/main/examples/H3-Character-Swap-Relay-V2.json)

Known graph bug: section **02 · H3 models & LoRA** must use `h3_character_swap_v1.5.safetensors`.

## Tiny first gen (12GB VRAM, 16GB system RAM)

This card fills fast. When VRAM fills, the model spills into RAM. 16GB RAM is the weak point.

**Do first**
- Close games, browsers with hardware accel if needed, and the local Qwen llama-server (Pip). Do not run Comfy and the 30B at once.
- Keep weights on `D:/H3_Models` (INT8 Ref2VA + INT8 text encoder). Skip NVFP4. Skip bf16 text encoder (~51GB).
- First clip: about 416x768, 2–3 seconds, 8 steps, CFG 1, batch 1, low-VRAM / offload on.

**Better gens once motion looks right**
- Raise resolution a little (still under ~0.5 MP) or length to 3–5 seconds, not both at once.
- Keep 8 steps if the turbo LoRA is loaded at strength 1.0. More steps without turbo eats VRAM for little gain.
- Gen small, then upscale (RealESRGAN 2x) instead of native 720p on a 3060 12GB.
- If the graph has history frames / keep colour, turn those on for longer clips so details do not drift.
- If Windows starts paging hard (disk light, RAM maxed), drop resolution. Offload to 16GB RAM will thrash.

**Grok’s job here**
Missing nodes, wrong LoRA in section 02, and VRAM settings. Not sitting on Gemini Lite while the graph is red.

Do not commit live graphs, stills of real people, or `.safetensors` into this repo.
