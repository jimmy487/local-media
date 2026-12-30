#!/usr/bin/env python3
"""Check a voice take without ears: missed or changed words, pace, long pauses.

  check.py take.wav "the script" [--language English] [--json words.json]
"""
import argparse, difflib, json, re, subprocess, tempfile
from pathlib import Path
from common import die, ffmpeg, model, need_free, run


def norm(text):
    return re.sub(r"[^\w ]", " ", re.sub(r"(?<=\d),(?=\d)", "", text.lower()).replace("'", "").replace("’", "")).split()


def pacing(words):
    """Speed of each phrase (split at pauses over 0.25 s) and pauses long enough to drag."""
    phrases = [[words[0]]]
    for prev, w in zip(words, words[1:]):
        gap = w["start"] - prev["end"]
        if gap > 0.25:
            phrases.append([])
        if gap > 0.7:
            print(f"PAUSE {gap:.1f}s after '{prev['word']}' at {prev['end']:.1f}s")
        phrases[-1].append(w)
    for ph in phrases:
        span = ph[-1]["end"] - ph[0]["start"]
        if len(ph) >= 3 and span > 0:
            rate = len(ph) / span
            note = "  SLOW" if rate < 2.0 else "  FAST" if rate > 4.5 else ""
            print(f"{ph[0]['start']:5.1f}s {rate:.1f} words/s{note}: {' '.join(w['word'] for w in ph)}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("audio")
    p.add_argument("script")
    p.add_argument("--language", default="English")
    p.add_argument("--json", help="write word timings here (for captions)")
    a = p.parse_args()
    if not Path(a.audio).exists():
        die(f"no such file: {a.audio}")
    need_free(3)
    with tempfile.TemporaryDirectory() as tmp:
        wav, txt, words = Path(tmp, "a.wav"), Path(tmp, "a.txt"), Path(tmp, "w.json")
        ffmpeg("-i", a.audio, "-ar", 16000, "-ac", 1, wav)
        run("audio", "audiocpp_cli", ["--task", "asr", "--family", "qwen3_asr", "--model", model("asr"), "--backend", "vulkan",
                                      "--audio", wav, "--text", "", "--language", a.language, "--text-out", txt], expect=txt)
        heard = txt.read_text().strip()
        run("audio", "audiocpp_cli", ["--task", "align", "--family", "qwen3_forced_aligner", "--model", model("aligner"),
                                      "--backend", "vulkan", "--audio", a.audio, "--text", a.script, "--language", a.language,
                                      "--words-out", words], expect=words)
        raw = json.loads(words.read_text())
        rate = int(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=sample_rate", "-of", "csv=p=0", a.audio],
                                  capture_output=True, text=True, check=True).stdout)
    timings = [{"word": w["word"], "start": round(w["start_sample"] / rate, 3), "end": round(w["end_sample"] / rate, 3)} for w in raw]
    if a.json:
        Path(a.json).write_text(json.dumps(timings, indent=1))
    x, y = norm(a.script), norm(heard)
    diffs = [(" ".join(x[i:j]), " ".join(y[k:l])) for tag, i, j, k, l in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes() if tag != "equal"]
    print(f"heard: {heard}")
    print("words: OK" if not diffs else "words: CHECK (script -> heard) " + "; ".join(f"'{s}' -> '{h}'" for s, h in diffs))
    if timings:
        pacing(timings)
    if a.json:
        print(f"timings: {a.json}")
    return timings


if __name__ == "__main__":
    main()
