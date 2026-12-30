# Website, app and game assets

## Plan first
List each asset with size, file name and where it goes. Read the project's colours and fonts and put the hex colours in every prompt.

## A matching set (icons, items, empty states)
1. Write one **style sentence** and reuse it word for word: "flat vector icon, bold dark outline, simple cel shading, centred on a plain white background".
2. Make the first item with `generate --model text --count 4`. Pick from the sheet.
3. Make the others by **editing that winner**: `edit -r winner.png "Change the liquid to bright blue. Keep the bottle shape, outline, shading, size, position and white background exactly the same"`.
   For a different object, restate the style as surfaces: "Replace the carrot with a seed bag. Draw it with the same flat solid colours, two-tone cel shading and thick black outline, with no fabric or metal texture."
4. `image.py sheet` the whole set and compare item by item: outline weight, number of shade tones, **surface texture** (cloth, wood and metal tend to turn photographic), size in frame.
   Name any item that differs. Redo it from the winner, not from another redo, before calling the set matched.

Editing from one winner holds style far better than separate generations.

## Heroes, textures, backgrounds
- Hero art: `generate` at 1344x768 and say which side stays empty for the headline.
- Keep real text in HTML, not baked into the picture.
- Textures: ask for "flat even lighting, straight top-down"; check the edges before calling one tileable.
- Upscale only the final pick.

## Limits
Backgrounds are opaque. If the asset needs transparency, say so and suggest a background remover; do not claim the white is transparent.

## Character lines
Design one voice per character, keep its file, and clone from it for every line. Name files by character and line.
