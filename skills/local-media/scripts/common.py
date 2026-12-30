"""Shared helpers: paths, catalogue, GPU detection, verified downloads, running the engines."""
import contextlib, hashlib, http.client, json, os, platform, shlex, shutil, subprocess, sys, tarfile, tempfile, urllib.request, zipfile
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
HOME = Path(os.environ.get("LOCAL_MEDIA_HOME", Path.home() / ".local/share/local-media"))
CATALOGUE = json.loads((SKILL / "models.json").read_text())
SYSTEM = "windows" if platform.system() == "Windows" else "linux"
PYTHON = "python" if SYSTEM == "windows" else "python3"


def die(message):
    sys.exit("ERROR: " + message)


def gpu():
    """(name, total_gb, free_gb) of the largest GPU, or None if it cannot be read."""
    if shutil.which("nvidia-smi"):
        r = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,memory.free", "--format=csv,noheader,nounits"],
                           capture_output=True, text=True)
        rows = [line.split(", ") for line in r.stdout.strip().splitlines()]
        if r.returncode == 0 and rows:
            n, t, f = max(rows, key=lambda x: float(x[1]))
            return n, float(t) / 1024, float(f) / 1024
    cards = []
    for d in Path("/sys/class/drm").glob("card[0-9]*/device"):
        try:
            total = int((d / "mem_info_vram_total").read_text())
            used = int((d / "mem_info_vram_used").read_text())
        except (OSError, ValueError):
            continue
        cards.append(("AMD GPU", total / 2**30, (total - used) / 2**30))
    return max(cards, key=lambda c: c[1]) if cards else None


def tier():
    """VRAM tier 8/12/16/24. LOCAL_MEDIA_VRAM overrides (needed for AMD on Windows)."""
    forced = os.environ.get("LOCAL_MEDIA_VRAM")
    if forced:
        total = float(forced)
    else:
        card = gpu()
        if not card:
            die("cannot read the GPU memory size. Set LOCAL_MEDIA_VRAM to your card's size in GB (8, 12, 16 or 24).")
        total = card[1]
    if total < 7.5:
        die(f"{total:.0f} GB of VRAM is below the 8 GB minimum for this skill.")
    return 24 if total >= 22 else 16 if total >= 15 else 12 if total >= 11 else 8


def need_free(gb):
    """Refuse to start when the card is already full. Never closes other programs."""
    card = gpu()
    if card and card[2] < gb and not os.environ.get("LOCAL_MEDIA_FORCE"):
        die(f"only {card[2]:.1f} GB of VRAM is free and this needs about {gb:.0f} GB. Something else is using the GPU. "
            "Ask the user to close it (or unload their local model); do not stop it yourself.")


def model_files(mid):
    entry = CATALOGUE["models"][mid]
    paths = [HOME / "models" / f["name"] for f in entry["files"]]
    if not all(p.exists() for p in paths):
        size = sum(f["size"] for f in entry["files"]) / 1e9
        die(f"model '{mid}' is not installed ({size:.1f} GB, {entry['licence']}; {entry['commercial']}). "
            f"Tell the user, and after a yes run: {PYTHON} {SKILL / 'scripts/setup.py'} --models {mid} --yes")
    return paths


def model(mid):
    return str(model_files(mid)[0])


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 22):
            h.update(chunk)
    return h.hexdigest()


def fetch(item, dest):
    """Resumable download, checked against the catalogue hash before it gets its real name."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_name(dest.name + ".part")
    have = part.stat().st_size if part.exists() else 0
    if have < item["size"]:
        req = urllib.request.Request(item["url"], headers={"Range": f"bytes={have}-"} if have else {})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                resumed = have and r.status == 206
                with open(part, "ab" if resumed else "wb") as out:
                    shutil.copyfileobj(r, out, 1 << 22)
        except (OSError, http.client.HTTPException) as e:
            die(f"{dest.name}: download failed ({e}). Run the same command again to continue.")
        if part.stat().st_size < item["size"]:  # dropped connection: keep the partial file
            die(f"{dest.name}: the connection dropped. Run the same command again to continue.")
    if sha256(part) != item["sha256"]:
        part.unlink()
        die(f"{dest.name}: hash mismatch, partial file deleted. Run setup again.")
    part.rename(dest)


def install_engine(name):
    spec = CATALOGUE["engines"][name][SYSTEM]
    root = HOME / "engines" / name
    if (root / ".ok").exists() and (root / ".ok").read_text() == spec["sha256"]:
        return
    archive = HOME / "downloads" / spec["name"]
    if not archive.exists():
        fetch(spec, archive)
    shutil.rmtree(root, ignore_errors=True)
    root.mkdir(parents=True)
    if archive.name.endswith(".zip"):
        with zipfile.ZipFile(archive) as z:
            z.extractall(root)
    else:
        with tarfile.open(archive) as t:
            t.extractall(root, filter="data")
    (root / ".ok").write_text(spec["sha256"])
    archive.unlink()


def binary(engine, name):
    name += ".exe" if SYSTEM == "windows" else ""
    found = next((HOME / "engines" / engine).rglob(name), None)
    if not found:
        die(f"engine '{engine}' is not installed. Run: {PYTHON} {SKILL / 'scripts/setup.py'} --engines --yes")
    if SYSTEM == "linux":
        found.chmod(0o755)
    return found


def run(engine, name, args, expect=None):
    exe = binary(engine, name)
    env = dict(os.environ)
    if SYSTEM == "linux":
        env["LD_LIBRARY_PATH"] = os.pathsep.join(filter(None, [str(exe.parent), env.get("LD_LIBRARY_PATH")]))
    # Escape hatch for unusual machines, e.g. LOCAL_MEDIA_SD_ARGS="--backend vulkan1"
    args = [*args, *shlex.split(os.environ.get(f"LOCAL_MEDIA_{engine.upper()}_ARGS", ""), posix=SYSTEM != "windows")]
    r = subprocess.run([str(exe), *map(str, args)], capture_output=True, text=True, errors="replace", env=env)
    if r.returncode or (expect and not Path(expect).exists()):
        die(f"{name} failed (exit {r.returncode}):\n" + (r.stdout + r.stderr)[-4000:])
    return r.stdout


@contextlib.contextmanager
def replacing(*targets):
    """Yield scratch paths; move them over the targets only if the whole job succeeds."""
    with tempfile.TemporaryDirectory(dir=targets[0].parent) as tmp:
        scratch = [Path(tmp) / t.name for t in targets]
        yield scratch
        for s, t in zip(scratch, targets):
            os.replace(s, t)


def ffmpeg(*args):
    if not shutil.which("ffmpeg"):
        die("ffmpeg is not installed. Ask the user to install it.")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)], check=True)
