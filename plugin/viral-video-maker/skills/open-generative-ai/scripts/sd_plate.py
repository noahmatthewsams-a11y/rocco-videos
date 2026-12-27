"""Free local AI background plate for an Inspector Rocco episode (stable-diffusion.cpp on CPU).

Generates one image with SD 1.5 (+ optional LCM LoRA for 6-step speed), then grades it to the channel
palette (deep purple-to-navy, cyan/pink highlights), lowers detail so it sits behind code-drawn scenes,
and writes a 1080x1920 PNG.

  pip install stable-diffusion-cpp-python --break-system-packages
  python3 sd_plate.py --model sd15.safetensors --lora lcm.safetensors --prompt "..." --out plate.png [--seed 7]
"""
import argparse, os
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance

ap = argparse.ArgumentParser()
ap.add_argument("--model", default=None)
ap.add_argument("--regrade", default=None, help="skip generation: re-grade an existing *_raw.png")
ap.add_argument("--keep", type=float, default=.22, help="share of the original colours kept (0..1)")
ap.add_argument("--y", type=int, default=150, help="vertical position of the plate on the 1080x1920 canvas")
ap.add_argument("--lora", default=None, help="LCM LoRA file for fast 6-step sampling")
ap.add_argument("--prompt", default="")
ap.add_argument("--negative", default="photo, photorealistic, people, person, face, crowd faces, text, letters, logo, watermark, signature, brand, blurry, lowres")
ap.add_argument("--out", required=True)
ap.add_argument("--seed", type=int, default=7)
ap.add_argument("--w", type=int, default=512)
ap.add_argument("--h", type=int, default=768)
ap.add_argument("--steps", type=int, default=0)
ap.add_argument("--blur", type=float, default=1.2)
ap.add_argument("--style", default=", cartoon background art, digital painting, night, deep purple and navy blue palette, cyan and pink glow", help="appended to the prompt")
ap.add_argument("--wtype", default="f16", help="weight type; f16 halves memory")
ap.add_argument("--raw", action="store_true", help="also save the ungraded image")
a = ap.parse_args()

if a.regrade:
    im = Image.open(a.regrade).convert("RGB")
else:
    from stable_diffusion_cpp import StableDiffusion
    style = a.style
    kw = dict(model_path=a.model, wtype=a.wtype, n_threads=os.cpu_count() or 2, vae_decode_only=True)
    if a.lora: kw["lora_model_dir"] = os.path.dirname(os.path.abspath(a.lora))
    sd = StableDiffusion(**kw)
    prompt = a.prompt + style + (f" <lora:{os.path.splitext(os.path.basename(a.lora))[0]}:1>" if a.lora else "")
    steps = a.steps or (6 if a.lora else 22)
    cfg = 1.5 if a.lora else 7.0
    gen = dict(prompt=prompt, negative_prompt=a.negative, width=a.w, height=a.h, seed=a.seed)
    try:
        imgs = sd.generate_image(**gen, sample_steps=steps, cfg_scale=cfg, sample_method="lcm" if a.lora else "euler_a")
    except TypeError:  # older/newer binding argument names
        imgs = sd.txt_to_img(**gen, sample_steps=steps, cfg_scale=cfg, sample_method="lcm" if a.lora else "euler_a")
    im = imgs[0].convert("RGB")
    if a.raw: im.save(os.path.splitext(a.out)[0] + "_raw.png")

# grade to the channel palette: map luminance onto navy -> purple -> cyan/pink, keep a little original colour
im = im.resize((1080, 1620), Image.LANCZOS)
arr = np.asarray(im).astype(np.float32) / 255
lum = arr @ np.array([.299, .587, .114])
stops = np.array([[8, 22, 44], [36, 18, 72], [90, 60, 150], [64, 214, 255], [255, 204, 51]], np.float32) / 255
pos = np.array([0, .3, .6, .85, 1.0])
graded = np.stack([np.interp(lum, pos, stops[:, c]) for c in range(3)], -1)
out = graded * (1 - a.keep) + arr * a.keep
img = Image.fromarray(np.clip(out * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(a.blur))
img = ImageEnhance.Brightness(img).enhance(.85)
canvas = Image.new("RGB", (1080, 1920), (8, 22, 44)); canvas.paste(img, (0, a.y))
# soft fade top and bottom into the background
g = np.ones((1920, 1), np.float32)
for y in range(1920):
    g[y] = min(1, max(0, (y - max(0, a.y)) / 160) if a.y > 0 else 1, max(0, (a.y + 1620 - y) / 220))
c = np.asarray(canvas).astype(np.float32); bg = np.array([8, 22, 44], np.float32)
c = c * g[:, :, None] + bg * (1 - g[:, :, None])
Image.fromarray(c.astype(np.uint8)).save(a.out)
print("saved", a.out)
