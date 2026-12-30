#!/usr/bin/env python3
"""Regenerate skills/local-media/models.json from the Hugging Face and GitHub APIs (needs `gh`)."""
import json, hashlib, subprocess, urllib.request, datetime
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "skills/local-media/models.json"
ENGINES = {"sd": ("leejet/stable-diffusion.cpp", "master-1352-400a530",
                  {"linux": "bin-Linux-Ubuntu-24.04-x86_64-vulkan.zip", "windows": "bin-win-vulkan-x64.zip"}),
           "audio": ("0xShug0/audio.cpp", "v0.9.9",
                     {"linux": "bin-ubuntu-x64-vulkan-portable.tar.gz", "windows": "bin-windows-x64-vulkan-portable.zip"})}
FREE = "commercial use allowed"
# id: (kind, licence, commercial note, [(repo, path)])
MODELS = {
 "zimage-q8": ("image", "Apache-2.0", FREE, [("leejet/Z-Image-Turbo-GGUF", "z_image_turbo-Q8_0.gguf")]),
 "zimage-q4": ("image", "Apache-2.0", FREE, [("leejet/Z-Image-Turbo-GGUF", "z_image_turbo-Q4_K.gguf")]),
 "zimage-vae": ("image", "Apache-2.0", FREE, [("Comfy-Org/z_image_turbo", "split_files/vae/ae.safetensors")]),
 "qwen3-4b-q8": ("image", "Apache-2.0", FREE, [("unsloth/Qwen3-4B-Instruct-2507-GGUF", "Qwen3-4B-Instruct-2507-Q8_0.gguf")]),
 "qwen3-4b-q4": ("image", "Apache-2.0", FREE, [("unsloth/Qwen3-4B-Instruct-2507-GGUF", "Qwen3-4B-Instruct-2507-Q4_K_M.gguf")]),
 "flux3-q8": ("image", "FLUX Kommunity License", "commercial use of outputs only if yearly revenue is under US$5M", [("leejet/flux-3-image-klein-GGUF", "flux3-image-klein-Q8_0.gguf")]),
 "flux3-q4": ("image", "FLUX Kommunity License", "commercial use of outputs only if yearly revenue is under US$5M", [("leejet/flux-3-image-klein-GGUF", "flux3-image-klein-Q4_K.gguf")]),
 "flux2-vae": ("image", "Apache-2.0", FREE, [("Comfy-Org/flux2-klein-4B", "split_files/vae/flux2-vae.safetensors")]),
 "qwen3vl-q8": ("image", "Apache-2.0", FREE, [("Qwen/Qwen3-VL-4B-Instruct-GGUF", "Qwen3VL-4B-Instruct-Q8_0.gguf")]),
 "qwen3vl-q4": ("image", "Apache-2.0", FREE, [("Qwen/Qwen3-VL-4B-Instruct-GGUF", "Qwen3VL-4B-Instruct-Q4_K_M.gguf")]),
 "qwen3vl-mmproj": ("image", "Apache-2.0", FREE, [("Qwen/Qwen3-VL-4B-Instruct-GGUF", "mmproj-Qwen3VL-4B-Instruct-F16.gguf")]),
 "kokoro": ("voice", "Apache-2.0", FREE, [("audio-cpp/audio.cpp-gguf", "Kokoro-82M-GGUF/kokoro-82m-q8_0.gguf")]),
 "cosyvoice3": ("voice", "Apache-2.0", FREE, [("audio-cpp/audio.cpp-gguf", "CosyVoice3-GGUF/cosyvoice3-q8_0.gguf")]),
 "chatterbox": ("voice", "MIT", FREE, [("audio-cpp/audio.cpp-gguf", "Chatterbox-GGUF/chatterbox-f16.gguf")]),
 "qwen-design": ("voice", "Apache-2.0", FREE, [("audio-cpp/audio.cpp-gguf", "Qwen3-TTS-12Hz-1.7B-VoiceDesign-GGUF/qwen3-tts-12hz-1.7b-voicedesign-q8_0.gguf")]),
 "qwen-clone": ("voice", "Apache-2.0", FREE, [("audio-cpp/audio.cpp-gguf", "Qwen3-TTS-12Hz-1.7B-Base-GGUF/qwen3-tts-12hz-1.7b-base-q8_0_v2.gguf")]),
 "voxcpm2": ("voice", "Apache-2.0", FREE, [("audio-cpp/audio.cpp-gguf", "VoxCPM2-GGUF/voxcpm2-q8_0.gguf")]),
 "asr": ("check", "Apache-2.0", FREE, [("audio-cpp/audio.cpp-gguf", "Qwen3-ASR-0.6B-GGUF/qwen3-asr-0.6b-q8_0.gguf")]),
 "aligner": ("check", "Apache-2.0", FREE, [("audio-cpp/audio.cpp-gguf", "Qwen3-ForcedAligner-0.6B-GGUF/qwen3-forced-aligner-0.6b-q8_0.gguf")]),
}
ESRGAN = {"esrgan-photo": "v0.1.0/RealESRGAN_x4plus.pth", "esrgan-art": "v0.2.2.4/RealESRGAN_x4plus_anime_6B.pth"}

def get(url):
    return urllib.request.urlopen(url, timeout=120).read()

trees, models = {}, {}
for mid, (kind, lic, note, files) in MODELS.items():
    out = []
    for repo, path in files:
        if repo not in trees:
            trees[repo] = {f["path"]: f for f in json.loads(get(f"https://huggingface.co/api/models/{repo}/tree/main?recursive=true"))}
        f = trees[repo][path]
        out.append({"name": path.split("/")[-1], "url": f"https://huggingface.co/{repo}/resolve/main/{path}", "size": f["size"], "sha256": f["lfs"]["oid"]})
    models[mid] = {"kind": kind, "licence": lic, "commercial": note, "files": out}
for mid, tail in ESRGAN.items():
    url = f"https://github.com/xinntao/Real-ESRGAN/releases/download/{tail}"
    data = get(url)
    models[mid] = {"kind": "image", "licence": "BSD-3-Clause", "commercial": FREE,
                   "files": [{"name": tail.split("/")[1], "url": url, "size": len(data), "sha256": hashlib.sha256(data).hexdigest()}]}
engines = {}
for name, (repo, tag, suffix) in ENGINES.items():
    assets = json.loads(subprocess.check_output(["gh", "api", f"repos/{repo}/releases/tags/{tag}"]))["assets"]
    engines[name] = {"tag": tag}
    for system, end in suffix.items():
        a = next(a for a in assets if a["name"].endswith(end))
        engines[name][system] = {"name": a["name"], "url": a["browser_download_url"], "size": a["size"], "sha256": a["digest"].split(":")[1]}
OUT.write_text(json.dumps({"checked": str(datetime.date.today()), "engines": engines, "models": models}, indent=1) + "\n")
print(len(models), "models,", len(engines), "engines ->", OUT)
