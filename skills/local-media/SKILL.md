---
name: local-media
description: Generate and edit images and speech locally on the user's own GPU (AMD or NVIDIA, 8 GB+), free and private. Use for website, app and game art, icons, illustrations, posters, thumbnails, photo edits, upscaling, voiceovers, narration, character voices, voice cloning and video assets (stills, voice, caption timings), when the user wants it local or no cloud image or voice service is set up.
compatibility: Linux or Windows, Python 3.12+, ffmpeg, a Vulkan GPU with 8 GB+ VRAM. Preset voices also need eSpeak-ng.
---

# local-media

Scripts live in `scripts/` next to this file. Run them with `python3 <skill folder>/scripts/...` (`python` on Windows).

## 1. First time
Run `setup.py` with no arguments. It shows the GPU and each model set with its size.
Run `setup.py --sets edit,voice,check` (comma-separated, only what the job needs) to see the download and licences, tell the user, and add `--yes` only after they agree.

| Set | For |
|---|---|
| `image` | photos and illustrations from text |
| `edit` | changing images, text in images, icons |
| `upscale` | 4x enlargement |
| `voice` | preset voices and voices invented from a description |
| `clone` | cloning a voice, directed acting, voice swap |
| `check` | verifying speech and getting word timings |

Install `check` with any voice set.

## 2. Pick the job, read one file
| The user wants | Read |
|---|---|
| any image | [references/images.md](references/images.md) |
| any speech | [references/voice.md](references/voice.md) |
| website or app art, icon sets, game assets | [recipes/assets.md](recipes/assets.md) |
| material for a video | [recipes/video.md](recipes/video.md) |
| marketing images or ads, narration, podcast, audiobook | [recipes/marketing-and-narration.md](recipes/marketing-and-narration.md) |
| an error or a slow run | [references/troubleshooting.md](references/troubleshooting.md) |

## Rules
- **Rewrite the request before sending it to a model.** Each reference says how. Raw user words give weak results.
- **Images:** look at every result yourself before showing it. Fix at most twice, then ask.
- **Voice:** you cannot hear. Run `check.py`, say what it measured and that you have not heard it, and let the user judge.
- **GPU:** run one job at a time. If a script says memory is full, tell the user. Never stop their programs.
- **Consent:** clone a voice only if it is the user's own, one designed here, or one they have written permission for. Label AI voices when published.
- **Licences:** before commercial use, check the model's `commercial` field in `models.json` and tell the user any limit.
- This makes stills and audio. It does not generate moving video.
