<p align="center"><img src="samples/banner.png" alt="local-media: pictures and voices from your own GPU"></p>

<p align="center">
  <b>Claude natively can't make pictures or speak. Your graphics card can.</b><br>
  Put that GPU to work. A cloud model does the thinking, local models do the making, and you just ask.
</p>

<p align="center">
  <a href="#install">Install</a> · <a href="#samples">Samples</a> · <a href="#download-size">Download size</a> · <a href="#speed-and-hardware">Hardware</a> · <a href="#licences">Licences</a>
</p>

| Before | "Turn this into winter" |
|:---:|:---:|
| ![A cabin by a lake in autumn light](samples/cabin.png) | ![The same cabin under snow](samples/cabin-winter.png) |

## Cloud brains, local muscle

You already own a powerful graphics card. This skill lets Claude use it.

| ☁️ Claude, in the cloud | 🖥️ Open models, on your GPU |
|---|---|
| understands what you want | paint the picture |
| writes the detailed prompt | speak the line |
| picks the right model for the job | edit, upscale and clone voices |
| looks at the picture and asks for fixes | transcribe the speech so Claude can check it |

Each does what it's best at. You get one conversation that can write your game, draw its icons and voice its shopkeeper.

## Why use it

- 🎨 **Art for what you're building:** hero images, icons, game assets, posters with readable lettering
- ✏️ **Edit by asking:** change the season, light or colour and keep the scene
- 🎙️ **Voices:** narration, characters designed from a description, voice cloning
- ✅ **Built-in checks:** Claude looks at each picture, and speech is transcribed and compared with your script
- 💸 **No image or voice bills:** no extra API keys, no per-picture or per-minute fees
- 🔴 **AMD welcome:** runs on Vulkan, with no ComfyUI or Python ML stack to set up

Images and audio are generated on your machine. Claude still sees your requests, and any picture it reviews, as in any chat.

## Just ask

| Say this | Get this |
|---|---|
| "Make a set of potion icons for my game" | a matching set in one style |
| "I need a hero image for my cabin rental site" | art sized for the page |
| "Make a poster: Stillwater Lake, cabins open all winter" | a poster with your exact words on it |
| "Narrate this tutorial in a friendly voice" | speech, checked against the script |
| "Give my video a voiceover, captions and stills" | the pieces, with word timings, ready to edit |

It makes stills and audio, not moving video. Picture backgrounds are opaque.

## Samples

<p align="center"><img src="samples/set.png" width="480" alt="Red, blue and green potion icons in one matching style"></p>
<p align="center"><img src="samples/poster.png" width="380" alt="Vintage travel poster reading Stillwater Lake, Cabins open all winter"></p>

**Listen:** [a voice designed from a description](samples/design.wav) · [that voice cloned onto a new line](samples/cosy.wav) · [a preset voice](samples/say.wav)

Everything here, including the banner, was made with this skill on an RX 7900 XTX. The banner and red potion were each picked from four, and the green potion took three tries.

## Install

In Claude Code:

```
/plugin marketplace add jimmy487/local-media
/plugin install local-media
```

Or copy `skills/local-media` into `~/.claude/skills/`.

Then ask Claude for a picture. It shows the download size and licences first, and fetches nothing until you agree.

**You need:** Linux or Windows, Python 3.12+, ffmpeg, and a Vulkan GPU with at least 8 GB of memory. Preset voices also need eSpeak-ng.

## Download size

The skill itself is tiny and contains no models. You download only the sets you want:

| Set | Download |
|---|---:|
| Photos from text | 11 GB |
| Editing, icons, text in images | 12 GB |
| Upscaling | 0.1 GB |
| Preset and designed voices | 3 GB |
| Voice cloning and conversion | 6 GB |
| Speech checking and caption timings | 2.3 GB |
| **Everything** | **about 34 GB** |

Sizes are for the 24 GB setting; smaller cards may fetch smaller files. The engines add about 0.15 GB.

## Speed and hardware

Measured at 1344x768 on **one card, an RX 7900 XTX (24 GB) on Linux**. The smaller settings were simulated on that same card.

| Setting | Photo | Edit | GPU memory used |
|---|---:|---:|---:|
| 8 GB | 16 s | 36 s | 4.3-4.8 GB |
| 12 GB | 20 s | 37 s | 6.8-7.4 GB |
| 16 GB | 14 s | 36 s | 6.8-7.2 GB |
| 24 GB | 14 s | 35 s | 6.9-7.7 GB |

Making several pictures at once can use more; four icons together peaked at about 10 GB on the 24 GB setting.

> [!NOTE]
> Real 8-16 GB cards, NVIDIA and Windows are **untested**. Expect smaller cards to be slower than this table. If you try one, please open an issue with your card and times.

## Licences

The code is [MIT](LICENSE). Each model has its own licence, shown before download, and most are Apache-2.0 or MIT.

**FLUX.3 Image Klein**, used for editing, icons and text in images, allows commercial use of its outputs only if your yearly revenue is under US$5M.

Clone only voices you own or have permission to use.

Built on [stable-diffusion.cpp](https://github.com/leejet/stable-diffusion.cpp) and [audio.cpp](https://github.com/0xShug0/audio.cpp).
