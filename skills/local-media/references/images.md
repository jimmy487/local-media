# Images

## Which command
| Job | Command | Model | Time on a 7900 XTX |
|---|---|---|---|
| photo, painting, scene | `image.py generate` | Z-Image Turbo | about 15 s |
| readable text, logo, poster, icon, flat art | `image.py generate --model text` | FLUX.3 Image Klein | about 16 s |
| change a picture, combine references | `image.py edit -r a.png [-r b.png]` | FLUX.3 Image Klein | about 15 s |
| 4x bigger | `image.py upscale` (`--art` for flat art) | Real-ESRGAN | about 6 s |

`--count 4` also writes a numbered contact sheet. Keep `--seed` to repeat a result.
Sizes are multiples of 16: 1024x1024, 1344x768 (16:9), 768x1344 (9:16), 832x1216 (poster).

## Writing the prompt: you are the prompt upsampler
Both models are built for long, concrete captions, and FLUX.3's maker says short prompts give noticeably weaker results. Turn the request into one paragraph of 60-200 words, in this order:

1. Framing: close-up, wide shot, overhead, eye level
2. Subject with 2-4 concrete traits
3. Setting
4. Light: direction, softness, time of day
5. Palette and mood
6. Medium: photograph, flat vector, watercolour, screen print
7. Photos only: lens and depth of field

- **No negative prompts.** Neither model uses them here, and naming a thing tends to draw it. Write "plain clean wall", not "no posters".
- **Z-Image** reads about 512 tokens; stay under roughly 300 words. Different seeds look very alike, so change the description to get variety.
- **Text in the image:** use `--model text`, put each string in quotes, and say where it sits and in what lettering. Keep strings short. Then read the image and check the spelling letter by letter.

## Editing
Say what to change **and what to keep**: "Change the season to winter with snow on the roof; keep the cabin and camera angle the same."

- Good: season, light, colour, style, removing one thing.
- Weak: adding a small part to a precise spot. Asked to add a cork, it put the cork inside the bottle. Say exactly where ("plugged into the top of the neck") or generate it from the start.
- Big composition changes: generate again instead.

## Checking a result
Read the image. Look at hands, faces, spelling, extra or floating parts, and whether it matches the request. For one flaw, edit it. For a wrong composition, rewrite the prompt. After two tries, show the user what you have and say what is still wrong.

## Not included
Transparent backgrounds, SVG output and anime-specialist models.
