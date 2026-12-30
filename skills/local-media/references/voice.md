# Voice

## Which engine
| Need | Command | Notes |
|---|---|---|
| plain narration, fast, many lines | `voice.py say --voice af_heart` | Kokoro, on CPU, fixed voices |
| a new voice from a description | `voice.py design` | Qwen3-TTS VoiceDesign |
| same voice across many lines | `voice.py clone` (CosyVoice3) | from 5-15 s of clean speech |
| the same, with acting direction | `clone --direct "..."` | CosyVoice3 only |
| second opinion on a clone | `--engine qwen` or `--engine voxcpm` | `setup.py --models qwen-clone` / `voxcpm2` |
| keep a performance, change the voice | `voice.py convert` | Chatterbox (MIT, no longer maintained) |

Kokoro voice ids start with language and sex: `af_`/`am_` American, `bf_`/`bm_` British. Examples: `af_heart`, `af_bella`, `am_michael`, `bf_emma`, `bm_george`.

## Keeping one character
A designed voice changes from run to run. So design **once**, let the user pick a take, then use that file as `--ref` for every later line. `--ref-text` must match the words in the clip exactly, or the clone drops or invents words.

## Describing a voice
Age, sex, accent, texture, pace, and the role they are playing:
"Man in his late forties, slightly gravelly deep voice, North American accent, a tradesman telling a story to a friend."

## Writing for speech
- Whole sentences a person would say aloud. Start with "So", "Now", "The thing is".
- Spell out what could be read two ways: "twenty twenty-six", "A P I".
- Punctuation is the direction: commas breathe, full stops land.
- Parts of about 10-20 seconds each, then `voice.py join`. Tiny clips sound disconnected.
- Mild instructions ("warm and teasing, like chatting with a friend") beat extreme ones. Shouting lines sound forced.

## Check every take
`check.py take.wav "the script" --json words.json`

| Report | Do |
|---|---|
| `words: CHECK` | read the difference; numbers written differently are fine, otherwise redo with another `--seed` or reword |
| `SLOW` / `FAST` | redo with another seed, or shorten the sentence |
| `PAUSE` | acceptable between sentences; redo if it is mid-sentence |

Make 3 seeds for anything that matters, keep the ones that pass, and give the user those to choose from. A pass means the words are right, not that it sounds good.

Never cut inside speech to fix pacing. Words run together and get clipped; record the line again.
