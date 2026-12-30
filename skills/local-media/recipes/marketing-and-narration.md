# Marketing and narration

## Social images, posters, ads
- Ask for the headline, offer and audience. Never invent prices, claims or reviews.
- Poster with text: `generate --model text`, each string quoted and placed. Check spelling.
- When exact wording, a logo or a font matters, generate the picture only and add text in HTML or a design tool.
- Product photos: `edit -r product.jpg "Place this product on ...; keep the product exactly as it is"`, then compare label and shape against the original.
- Tell the user the licence limit of the model used.

## Narration, audiobook, podcast, tutorial
1. Split the text at paragraph or scene breaks into numbered parts.
2. Choose one voice. Kokoro `say` for long, plain reading; a cloned designed voice for character.
3. Generate part by part, `check.py` each, redo only failures.
4. `voice.py join part-*.wav -o full.wav --gap 0.6`.
5. Tell the user which parts needed retries so they can listen there first.

Two speakers: one reference file per speaker, one file per turn, then join in order.
