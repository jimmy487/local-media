# Material for a video

This skill makes stills, voice and caption timings. An editor or a code tool (ffmpeg, Remotion, HyperFrames) assembles them.

1. **Script** first, written for speech. Get the user's yes.
2. **Voice** next, because it sets every duration. `check.py voice.wav "script" --json words.json` gives each word's start and end in seconds for captions.
3. **Shot list** from the timings: one still per 3-6 seconds.
4. **Stills** at the video's shape (1344x768 or 768x1344). Reuse one style sentence. For a recurring character or place, `edit -r first-shot.png` so it stays the same.
5. Look at all stills together with `image.py sheet`.
6. **Thumbnail**: `--model text`, few large words.

A simple assembly gives each still a slow zoom and joins them under the voice with ffmpeg.
