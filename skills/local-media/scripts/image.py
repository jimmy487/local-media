#!/usr/bin/env python3
"""Local image generation, editing and upscaling (stable-diffusion.cpp).

  image.py generate "prompt" -o out.png [--size 1024x1024] [--count 4] [--seed 7] [--model photo|text]
  image.py edit "instruction" -r in.png [-r ref2.png] -o out.png
  image.py upscale in.png -o out.png [--art]
  image.py sheet a.png b.png c.png -o sheet.png
"""
import argparse, random, time
from pathlib import Path
from common import die, ffmpeg, model, need_free, replacing, run, tier


def stack(t):
    """Model flags per VRAM tier. Below 24 GB the weights wait in system RAM."""
    q = "q4" if t == 8 else "q8"
    enc = "q8" if t == 24 else "q4"
    flags = ["--attn-type", "flash", "--conv-direct", "auto,vae=on", "--max-vram", {8: 6.5, 12: 10, 16: 13.5, 24: 20}[t]]
    if t < 24:
        flags.append("--offload-to-cpu")
    if t <= 12:
        flags.append("--vae-tiling")
    return q, enc, flags


def diffusion(a, prompt, refs):
    t = tier()
    need_free({8: 6, 12: 8, 16: 8, 24: 11}[t])
    q, enc, flags = stack(t)
    kind = "text" if refs or a.model == "text" else "photo"
    if kind == "photo":
        args = ["--diffusion-model", model(f"zimage-{q}"), "--vae", model("zimage-vae"), "--llm", model(f"qwen3-4b-{enc}"), "--steps", 8 if a.steps is None else a.steps]
    else:
        args = ["--diffusion-model", model(f"flux3-{q}"), "--vae", model("flux2-vae"), "--llm", model(f"qwen3vl-{enc}"), "--steps", 16 if a.steps is None else a.steps]
        if refs:
            args += ["--llm_vision", model("qwen3vl-mmproj")]
            for r in refs:
                args += ["-r", r]
    out = Path(a.output).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    seed = a.seed if a.seed is not None else random.randrange(1 << 30)
    outputs = [out] if a.count == 1 else [out.with_name(f"{out.stem}-{i}{out.suffix}") for i in range(a.count)]
    args += ["-p", prompt, "--cfg-scale", 1.0, "--sampling-method", "euler", "-s", seed, "-b", a.count,
             "--disable-image-metadata"]  # metadata would embed home-folder paths and prompts
    if a.size:
        w, h = a.size.lower().split("x")
        args += ["-W", int(w), "-H", int(h)]
    start = time.time()
    with replacing(*outputs) as scratch:
        target = scratch[0] if a.count == 1 else scratch[0].with_name(f"{out.stem}-%d{out.suffix}")
        run("sd", "sd-cli", args + ["-o", target] + flags, expect=scratch[0])
        if not all(s.exists() for s in scratch):
            die("the engine wrote fewer images than requested; nothing was replaced")
    print(f"{kind} model, seed {seed} (+1 per extra image), {time.time() - start:.0f}s")
    for o in outputs:
        print(o)
    if a.count > 1:
        sheet(outputs, out.with_name(f"{out.stem}-sheet.png"))


def sheet(images, out):
    """Numbered left to right, top to bottom, starting at 1."""
    n = len(images)
    cols = n if n <= 3 else 2 if n == 4 else 3 if n <= 9 else 4
    inputs, graph = [], ""
    for i, img in enumerate(images):
        inputs += ["-i", img]
        graph += f"[{i}]scale=512:512:force_original_aspect_ratio=decrease,pad=512:512:-1:-1:gray,setsar=1[s{i}];"
    graph += "".join(f"[s{i}]" for i in range(len(images))) + f"concat=n={len(images)}:v=1:a=0,tile={cols}x{-(-len(images) // cols)}:padding=8:color=white"
    ffmpeg(*inputs, "-filter_complex", graph, "-frames:v", 1, out)
    print(f"contact sheet (order: left to right, top to bottom): {out}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("generate", "edit"):
        s = sub.add_parser(name)
        s.add_argument("prompt")
        s.add_argument("-o", "--output", required=True)
        s.add_argument("--size", help="WIDTHxHEIGHT, multiples of 16")
        s.add_argument("--count", type=int, default=1)
        s.add_argument("--seed", type=int)
        s.add_argument("--steps", type=int)
        if name == "generate":
            s.add_argument("--model", choices=["photo", "text"], default="photo")
        else:
            s.add_argument("-r", "--ref", action="append", required=True)
    s = sub.add_parser("upscale")
    s.add_argument("input")
    s.add_argument("-o", "--output", required=True)
    s.add_argument("--art", action="store_true", help="for drawings, logos, anime")
    s = sub.add_parser("sheet")
    s.add_argument("images", nargs="+")
    s.add_argument("-o", "--output", required=True)
    a = p.parse_args()

    if getattr(a, "count", 1) < 1:
        die("--count must be 1 or more")
    for f in getattr(a, "ref", None) or getattr(a, "images", None) or ([a.input] if a.cmd == "upscale" else []):
        if not Path(f).exists():
            die(f"no such file: {f}")
    if a.cmd == "generate":
        diffusion(a, a.prompt, [])
    elif a.cmd == "edit":
        a.model = "text"
        diffusion(a, a.prompt, a.ref)
    elif a.cmd == "sheet":
        sheet(a.images, a.output)
    else:
        need_free(2)
        with replacing(Path(a.output).resolve()) as (scratch,):
            run("sd", "sd-cli", ["-M", "upscale", "--upscale-model", model("esrgan-art" if a.art else "esrgan-photo"),
                                 "-i", a.input, "-o", scratch,
                                 "--disable-image-metadata"], expect=scratch)
        print(a.output)


if __name__ == "__main__":
    main()
