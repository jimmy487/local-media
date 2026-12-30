![local-media: pictures and voices from your own GPU](samples/banner.png)

# local-media

**Claude natively can't make pictures or speak. Your graphics card can.**

Add this skill and ask in plain words. Claude writes the prompt, runs the model on your GPU, looks at the picture, fixes what's wrong and hands you the file.

![A matching set of potion icons](samples/set.png)

- 🎨 **Art for what you're building:** heroes, icons, game assets, posters with real lettering
- ✏️ **Edit by asking:** "make it winter" keeps your scene and changes the season
- 🎙️ **Voices:** narration, characters designed from a description, voice cloning
- ✅ **Checks its own work:** speech is transcribed and compared with your script, with word timings for captions
- 💸 **No image or voice bills:** no extra API keys, no per-picture or per-minute fees
- ⚡ **Quick:** about 15 seconds a picture on an RX 7900 XTX
- 🔴 **AMD welcome:** runs on Vulkan, with no ComfyUI or Python ML stack to set up

Images and audio are generated on your machine. Claude still sees your requests, and any picture it reviews, as in any chat.

## What you can make
| Ask Claude | You get |
|---|---|
| "Make a set of potion icons for my game" | a matching set in one style |
| "I need a hero image for my cabin rental site" | art sized for the page |
| "Make a poster: Stillwater Lake, cabins open all winter" | a poster with correct lettering |
| "Turn this summer photo into winter" | the same scene, changed |
| "Narrate this tutorial in a friendly voice" | speech, checked word for word |
| "Give my video a voiceover, captions and stills" | the pieces, with word timings |

## Samples
Made by the scripts in this repo on an RX 7900 XTX, including the banner. The banner and the red potion were each picked from four and the green one took three tries; the other samples are single runs.

| | |
|---|---|
| ![cabin](samples/cabin.png) generate | ![winter](samples/cabin-winter.png) edit |
| ![poster](samples/poster.png) poster | ![set](samples/set.png) matching set |

Voice: [designed voice](samples/design.wav), [clone of it](samples/cosy.wav), [preset voice](samples/say.wav).

## Download size
Models are large. You download only the sets you need, and nothing before you agree. Sizes on the 24 GB setting (smaller cards may fetch smaller files):

| Set | Download |
|---|---|
| Photos from text | 11 GB |
| Editing, icons, text in images | 12 GB |
| Upscaling | 0.1 GB |
| Preset and designed voices | 3 GB |
| Voice cloning and conversion | 6 GB |
| Speech checking and caption timings | 2.3 GB |
| **Everything** | **about 34 GB** |

The engines add about 0.15 GB.

## Install
```
/plugin marketplace add jimmy487/local-media
/plugin install local-media
```
Or copy `skills/local-media` into `~/.claude/skills/`. Then ask Claude for a picture. It shows download sizes and licences before fetching anything.

You need Linux or Windows, Python 3.12+, ffmpeg and a Vulkan GPU. Preset voices also need eSpeak-ng.

## Hardware: what is actually tested
Tested only on an RX 7900 XTX (24 GB), Linux. The 8, 12 and 16 GB settings were run **on that card** with the same model files and memory flags:

| Setting | Photo 1344x768 | Edit | Extra VRAM at peak |
|---|---|---|---|
| 8 GB | 16 s | 16 s | 4.3-4.8 GB |
| 12 GB | 20 s | 19 s | 6.8-7.3 GB |
| 16 GB | 14 s | 12 s | 6.8-7.2 GB |
| 24 GB | 14 s | 15 s | 7-10 GB |

Real smaller cards, NVIDIA and Windows are **untested**. Expect them to be slower than this table. Reports welcome.

## Licences
The code is MIT. Models have their own, shown before download. Most are Apache-2.0 or MIT. **FLUX.3 Image Klein** (editing and text) allows commercial use of outputs only under US$5M yearly revenue.

Clone only voices you own or have permission for.
