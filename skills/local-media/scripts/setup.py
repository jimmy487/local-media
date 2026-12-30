#!/usr/bin/env python3
"""Install engines and models. Without --yes it only prints what would be downloaded.

  setup.py --sets image,edit,voice          sets: image edit upscale voice clone check
  setup.py --models kokoro,voxcpm2 --yes
  setup.py --sets image --link-from DIR     reuse model files you already have (matched by size and hash)
"""
import argparse, os, shutil, sys
from pathlib import Path
from common import CATALOGUE, HOME, die, fetch, gpu, install_engine, sha256, tier


def sets(t):
    q = "q4" if t == 8 else "q8"
    enc = "q8" if t == 24 else "q4"
    return {
        "image": [f"zimage-{q}", "zimage-vae", f"qwen3-4b-{enc}"],
        "edit": [f"flux3-{q}", "flux2-vae", f"qwen3vl-{enc}", "qwen3vl-mmproj"],
        "upscale": ["esrgan-photo", "esrgan-art"],
        "voice": ["kokoro", "qwen-design"],
        "clone": ["cosyvoice3", "chatterbox"],
        "check": ["asr", "aligner"],
    }


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--sets", default="")
    p.add_argument("--models", default="")
    p.add_argument("--engines", action="store_true")
    p.add_argument("--link-from", action="append", default=[])
    p.add_argument("--yes", action="store_true")
    a = p.parse_args()

    card = gpu()
    t = tier()
    print(f"GPU: {card[0] + f', {card[1]:.0f} GB ({card[2]:.1f} GB free)' if card else 'unknown'} -> tier {t} GB")
    table = sets(t)
    want = [m for m in a.models.split(",") if m]
    for s in filter(None, a.sets.split(",")):
        if s not in table:
            die(f"unknown set '{s}'. Choose from: {' '.join(table)}")
        want += table[s]
    if not want and not a.engines:
        print("Sets for this card:")
        for name, ids in table.items():
            gb = sum(f["size"] for i in ids for f in CATALOGUE["models"][i]["files"]) / 1e9
            print(f"  {name:8} {gb:5.1f} GB  {' '.join(ids)}")
        return

    todo = []
    for mid in dict.fromkeys(want):
        entry = CATALOGUE["models"].get(mid) or die(f"unknown model '{mid}'")
        for f in entry["files"]:
            dest = HOME / "models" / f["name"]
            if not dest.exists() or dest.stat().st_size != f["size"]:
                todo.append((mid, entry, f))

    for folder in a.link_from:
        sizes = {}
        for path in Path(folder).expanduser().rglob("*"):
            if path.is_file():
                sizes.setdefault(path.stat().st_size, []).append(path)
        for item in list(todo):
            f = item[2]
            match = next((x for x in sizes.get(f["size"], []) if sha256(x) == f["sha256"]), None)
            if match:
                (HOME / "models").mkdir(parents=True, exist_ok=True)
                dest = HOME / "models" / f["name"]
                dest.unlink(missing_ok=True)
                try:
                    os.symlink(match.resolve(), dest)
                except OSError:  # Windows without developer mode
                    shutil.copyfile(match, dest)
                print(f"linked {f['name']} <- {match}")
                todo.remove(item)

    for mid, entry, f in todo:
        print(f"  {mid:15} {f['size'] / 1e9:5.1f} GB  {entry['licence']}; {entry['commercial']}")
    print(f"To download: {sum(x[2]['size'] for x in todo) / 1e9:.1f} GB of models, plus engines (about 0.15 GB), into {HOME}")
    if not a.yes:
        print("Nothing downloaded. Show this to the user and rerun with --yes if they agree.")
        return
    for engine in CATALOGUE["engines"]:
        install_engine(engine)
        print(f"engine {engine} ready")
    for _, _, f in todo:
        (HOME / "models" / f["name"]).unlink(missing_ok=True)
        print(f"downloading {f['name']} ...", flush=True)
        fetch(f, HOME / "models" / f["name"])
    print("Done.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit("\nStopped. Run the same command again to continue where it left off.")
