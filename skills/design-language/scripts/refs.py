"""Collect references of any kind into one folder of images. Needs ffmpeg.

python3 refs.py --as style ./brand-folder demo.mp4 https://apps.apple.com/us/app/x/id123 https://site.com/pic.png
--as style   how it should look (default)
--as subject who or what must stay the same: mascot, product, logo
--as layout  composition to borrow
"""
import argparse, json, pathlib, re, shutil, subprocess, sys, tempfile, urllib.request

IMAGE = {".png", ".jpg", ".jpeg", ".webp", ".heic", ".bmp", ".tiff"}
VIDEO = {".mp4", ".mov", ".webm", ".gif", ".m4v"}

def fetch(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read()

def ffmpeg(*args):
    return subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)], capture_output=True, text=True)

def expand(src, tmp):
    """Turn one input into local files."""
    if re.match(r"https?://", src):
        app = re.search(r"apps\.apple\.com/(?:(\w\w)/)?.*?id(\d+)", src)
        if app:
            found = json.loads(fetch(f"https://itunes.apple.com/lookup?id={app[2]}&country={app[1] or 'us'}"))["results"]
            if not found:
                print("no App Store listing for", src); return []
            urls = [found[0]["artworkUrl512"]] + found[0].get("screenshotUrls", [])[:6]
            urls = [urls[0]] + [re.sub(r"/\d+x\d+bb\.\w+$", "/1290x2796bb.png", u) for u in urls[1:]]
        else:
            urls = [src]
        files = []
        for u in urls:
            ext = pathlib.PurePosixPath(u.split("?")[0]).suffix.lower()
            f = tmp / f"dl-{len(list(tmp.iterdir()))}{ext if ext in IMAGE | VIDEO else '.png'}"
            f.write_bytes(fetch(u)); files.append(f)
        return files
    p = pathlib.Path(src).expanduser()
    if p.is_dir():
        return sorted(f for f in p.rglob("*") if f.suffix.lower() in IMAGE | VIDEO and not f.name.startswith("."))
    if not p.exists():
        sys.exit(f"not found: {src}")
    return [p]

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("inputs", nargs="+")
    a.add_argument("--as", dest="role", choices=["style", "subject", "layout"], default="style")
    a.add_argument("--out", default="design/references")
    a.add_argument("--frames", type=int, default=6, help="stills to take from each video")
    o = a.parse_args()
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg is missing. On a Mac: brew install ffmpeg")
    out = pathlib.Path(o.out) / o.role
    out.mkdir(parents=True, exist_ok=True)
    n = len(list(out.glob("*.png")))
    fit = "scale='min(1280,iw)':'min(1280,ih)':force_original_aspect_ratio=decrease"
    with tempfile.TemporaryDirectory() as t:
        for src in o.inputs:
            for f in expand(src, pathlib.Path(t)):
                if f.suffix.lower() in VIDEO:
                    d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                       capture_output=True, text=True).stdout.strip()
                    length = float(d) if re.match(r"[\d.]+$", d) else 1
                    jobs = [["-ss", length * (i + 0.5) / o.frames, "-i", f] for i in range(o.frames)]
                else:
                    jobs = [["-i", f]]
                for j in jobs:
                    dest = out / f"{n + 1:02d}.png"
                    r = ffmpeg(*j, "-frames:v", 1, "-vf", fit, dest)
                    if r.returncode or not dest.exists():
                        print("skipped", f.name, r.stderr.strip()[:120]); continue
                    n += 1; print(dest, "<-", f.name if f.parent != pathlib.Path(t) else src)
    board = out.parent / f"{o.role}-board.png"
    ffmpeg("-start_number", 1, "-i", out / "%02d.png", "-frames:v", 1, "-vf",
           f"scale=360:480:force_original_aspect_ratio=decrease,pad=380:500:(ow-iw)/2:(oh-ih)/2:white,tile=5x{max(1, -(-n // 5))}:color=white", board)
    print(n, o.role, "references. Look at them all at once:", board)

if __name__ == "__main__":
    main()
