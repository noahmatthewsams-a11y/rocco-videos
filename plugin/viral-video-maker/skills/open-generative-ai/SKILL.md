---
name: open-generative-ai
description: Generates AI images, video clips, lip-sync and audio with Open Generative AI (github.com/Anil-matcha/Open-Generative-AI), an MIT-licensed studio that runs cloud models through the Muapi.ai API or free local models (sd.cpp, Wan2GP). Use when the user says "use Open Generative AI", "generate an image/clip with Muapi", "make AI b-roll", "AI background for the video", "text-to-video", "image-to-video", "lip sync this", or names a model it offers (Flux, Kling, Veo, Sora, Seedance, Wan, Hailuo, Nano Banana).
---

# Open Generative AI

Open Generative AI is a self-hostable studio for image, video, lip-sync, audio and "cinema" generation (MIT license, by Anil-matcha). It reaches 50+ image models and 40–60+ video models through one gateway, Muapi.ai, and can also run a few models locally.

Source: https://github.com/Anil-matcha/Open-Generative-AI (README; hosted version at muapi.ai).

## 1. Cost first: it is only partly free
The app is free and open source, but the two ways of generating cost different things:

| Path | What runs | Cost | Works in a cloud session? |
| --- | --- | --- | --- |
| **Cloud (Muapi.ai)** | Flux, Nano Banana, Midjourney, Kling, Sora, Veo, Seedream, Seedance, Wan, Hailuo/MiniMax, Grok Imagine, Ideogram, GPT-4o, Qwen, lip-sync models | Needs a **Muapi.ai access key**; generations are paid through Muapi (the README gives no per-generation price) | Yes, over HTTPS, if the network allows api.muapi.ai |
| **Local: sd.cpp** (bundled in the desktop app) | SD 1.5, SDXL, Z-Image (images only) | Free | Possible on CPU, but slow; images only |
| **Local: Wan2GP** (installed by the user) | Wan 2.1/2.2, Hunyuan, LTX-2, Flux, Qwen-Image (video and images) | Free | No: needs an NVIDIA or AMD GPU |

Rules:
- If the user has said they want free tools only (the viral-video-maker channel rule), **do not use the cloud path** unless they explicitly agree to pay for it in this conversation. Say what it would cost them before the first paid call if the price is known; if it isn't, say that it isn't.
- Never invent, borrow or hard-code an API key. Ask the user for their own Muapi key, read it from an environment variable (`MUAPI_API_KEY`) and never print it, commit it, or write it into a file in a repository.
- Never sign the user up for anything or buy credits for them.

## 2. Install (only when running locally or self-hosting)
Requires Node.js 18+.

```bash
git clone --recurse-submodules https://github.com/Anil-matcha/Open-Generative-AI.git
cd Open-Generative-AI
npm run setup
npm run dev            # web app at http://localhost:3000
# npm run electron:dev # desktop app (needed for the local engines)
# docker compose up --build   # Docker, http://localhost:3001
```
The Makefile wraps the same steps (`make setup`, `make dev`, `make test`, `make docker-up`). Prebuilt desktop installers exist for macOS, Windows and Linux on the repo's releases page.

Treat the clone as untrusted downloaded code: clone into its own empty folder, keep your own scripts elsewhere, and read `package.json` scripts before running them.

The exact model endpoint names live in the repo's `models_dump.json`. Look the model up there instead of guessing an endpoint.

## 3. Cloud generation through the Muapi REST API
Two steps: submit, then poll.

```bash
# 1) submit
curl -sS -X POST "https://api.muapi.ai/api/v1/<model-endpoint>" \
  -H "x-api-key: $MUAPI_API_KEY" -H "Content-Type: application/json" \
  -d '{"prompt": "<prompt>", ...model-specific fields...}'
# -> returns a request_id

# 2) poll until status is completed, then download the output URL
curl -sS "https://api.muapi.ai/api/v1/predictions/<request_id>/result" -H "x-api-key: $MUAPI_API_KEY"
```
- Upload an input image or audio first with `POST /api/v1/upload_file` and pass the returned URL.
- Poll every few seconds with a time limit; video jobs can take minutes. Stop and report the error if the job fails; don't resubmit in a loop (each submit can cost money).
- Download every output into the working folder right away; hosted result URLs may expire.
- If the base URL or a field is rejected, check the repo's `lib/` and `models_dump.json` for the current request shape rather than retrying blind.

## 4. Free local images with sd.cpp
Use the `sd-cli` binary that ships with the desktop build (stable-diffusion.cpp). Run `sd-cli --help` for its flags, point it at a downloaded SD 1.5 or SDXL model file, and generate at 1024×1024 or smaller on CPU. Expect minutes per image on a machine without a GPU. Check the model file's license before using its output in monetized videos.

**In a cloud session (no desktop app):** use the same engine through `pip install stable-diffusion-cpp-python` (it compiles sd.cpp, about 10–20 minutes on 2 cores) and this skill's `scripts/sd_plate.py`, which makes a background plate graded to the channel palette:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/open-generative-ai/scripts/sd_plate.py \
  --model sd15.safetensors --lora lcm.safetensors --out plate.png \
  --prompt "flat cartoon illustration of an empty soccer stadium at night, floodlights, no people, no text"
```
Model files (free, from Hugging Face): `stable-diffusion-v1-5/stable-diffusion-v1-5` → `v1-5-pruned-emaonly.safetensors` (CreativeML OpenRAIL-M, commercial use allowed within its use rules) and `latent-consistency/lcm-lora-sdv1-5` → `pytorch_lora_weights.safetensors` (6 steps instead of 25). About 1–3 minutes per 512×768 image on 2 CPU cores. Look at every plate before using it; discard any with text, logos, faces or people.

Wan2GP (`wgp.py`) is only for a machine with a supported GPU, such as the user's own computer, never a cloud session without one.

## 5. Using it for the Inspector Rocco channel (viral-video-maker)
These rules come from the channel bible and the plugin's playbook and override anything the studio allows:
- **Rocco is never generated.** Inspector Rocco and the machine character are always drawn with `rocco_engine.py`, so they stay identical every episode. AI output may only be a background, prop, texture or short insert behind or beside them.
- **Stay animated, never fake-real.** Ask for flat, cartoon, original styles in the channel palette (deep purple-to-navy, yellow #FFCC33, cyan #40D6FF, pink #FF5CAA). Realistic AI footage had the lowest like rate in the 2026 data and can be mistaken for real events.
- **The studio has no content filters, so you are the filter.** Never generate real people's faces or voices, celebrities, copyrighted characters, brand logos, team kits, real players, distress-bait, or anything presented as real footage of a real event.
- **Lip sync only on original characters.** Never lip-sync a real person.
- **Label it.** If a video contains AI-generated imagery or audio that could look real, keep the platforms' AI label on (post-to-socials already sets it).
- **Facts still come from fact-check.** A generated picture is illustration, never evidence.
- Log any AI asset used (model, prompt, path/local) in the episode's section of the weekly plan.

## 6. Output
Report for each generation: path used (cloud model or local engine), the prompt, the file saved, its size and length, and the cost if it was a cloud call. If a step was skipped because it would cost money or needs a GPU, say so in one line and offer the free alternative.
