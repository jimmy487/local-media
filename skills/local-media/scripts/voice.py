#!/usr/bin/env python3
"""Local speech (audio.cpp).

  voice.py say "text" -o out.wav [--voice af_heart] [--speed 1.0]        preset voices, runs on CPU
  voice.py design "text" "voice description" -o out.wav                  invent a voice from words
  voice.py clone "text" --ref me.wav --ref-text "words in me.wav" -o out.wav [--engine cosyvoice|qwen|voxcpm] [--direct "how to say it"]
  voice.py convert take.wav --ref voice.wav -o out.wav                   keep the acting, swap the voice
  voice.py join a.wav b.wav c.wav -o all.wav [--gap 0.4]
Add --seed N to get another take.
"""
import argparse, time
from pathlib import Path
from common import die, ffmpeg, model, need_free, replacing, run


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("say")
    s.add_argument("text")
    s.add_argument("--voice", default="af_heart")
    s.add_argument("--speed", type=float, default=1.0)
    s = sub.add_parser("design")
    s.add_argument("text")
    s.add_argument("description")
    s = sub.add_parser("clone")
    s.add_argument("text")
    s.add_argument("--ref", required=True)
    s.add_argument("--ref-text", required=True)
    s.add_argument("--engine", choices=["cosyvoice", "qwen", "voxcpm"], default="cosyvoice")
    s.add_argument("--direct", help="acting instruction (cosyvoice only)")
    s = sub.add_parser("convert")
    s.add_argument("input")
    s.add_argument("--ref", required=True)
    s = sub.add_parser("join")
    s.add_argument("inputs", nargs="+")
    s.add_argument("--gap", type=float, default=0.4)
    for s in sub.choices.values():
        s.add_argument("-o", "--output", required=True)
        s.add_argument("--seed", type=int, default=1)
    a = p.parse_args()

    out = Path(a.output).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    for f in [getattr(a, "ref", None), getattr(a, "input", None), *getattr(a, "inputs", [])]:
        if f and not Path(f).exists():
            die(f"no such file: {f}")

    if a.cmd == "join":
        inputs, graph = [], ""
        for i, f in enumerate(a.inputs):
            inputs += ["-i", f]
            graph += f"[{i}]aresample=48000,aformat=channel_layouts=mono,apad=pad_dur={a.gap}[a{i}];"
        graph += "".join(f"[a{i}]" for i in range(len(a.inputs))) + f"concat=n={len(a.inputs)}:v=0:a=1"
        ffmpeg(*inputs, "-filter_complex", graph, out)
        print(out)
        return

    backend = "vulkan"
    if a.cmd == "say":
        backend = "cpu"
        args = ["--task", "tts", "--family", "kokoro_tts", "--model", model("kokoro"), "--text", a.text,
                "--voice-id", a.voice, "--speaking-rate", a.speed, "--threads", 8]
        # Needs eSpeak-ng (GPL, installed by the user). Odd locations: AUDIOCPP_ESPEAK_LIBRARY / AUDIOCPP_ESPEAK_DATA.
    elif a.cmd == "design":
        need_free(5)
        args = ["--task", "vdes", "--family", "qwen3_tts", "--model", model("qwen-design"), "--text", a.text, "--instruct", a.description]
    elif a.cmd == "convert":
        need_free(3)
        args = ["--task", "vc", "--family", "chatterbox", "--model", model("chatterbox"), "--audio", a.input, "--voice-ref", a.ref]
    else:
        need_free(5)
        if a.direct and a.engine != "cosyvoice":
            die("--direct works with --engine cosyvoice only")
        if a.engine == "cosyvoice":
            args = ["--task", "tts" if a.direct else "clon", "--family", "cosyvoice3", "--model", model("cosyvoice3"),
                    "--request-option", f"template_name={'instruct' if a.direct else 'zero_shot'}"]
            if a.direct:
                args += ["--request-option", f"instruct={a.direct}"]
        elif a.engine == "qwen":
            args = ["--task", "tts", "--family", "qwen3_tts", "--model", model("qwen-clone")]
        else:
            args = ["--task", "tts", "--family", "voxcpm2", "--model", model("voxcpm2")]
        args += ["--text", a.text, "--voice-ref", a.ref, "--reference-text", a.ref_text]

    start = time.time()
    with replacing(out) as (scratch,):
        run("audio", "audiocpp_cli", args + ["--backend", backend, "--seed", a.seed, "--out", scratch], expect=scratch)
    print(f"{out}  (seed {a.seed}, {time.time() - start:.0f}s). You cannot hear it: run check.py, then ask the user to listen.")


if __name__ == "__main__":
    main()
