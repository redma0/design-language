"""Generate assets with fal. Needs FAL_KEY in the environment. Every run costs money.

python3 gen.py image  out.png "prompt" --style design/references/style --subject mascot.png --ratio 1:1 --n 4
python3 gen.py cutout out.png in.png                    transparent background
python3 gen.py 3d     out.glb in.png                    textured 3D model
python3 gen.py loop   out.mp4 in.png "what moves"       5s video that starts and ends on the same frame
Add --dry-run to see what would be sent without paying.
"""
import argparse, base64, json, mimetypes, os, pathlib, sys, time, urllib.error, urllib.request

LIMIT = 14  # most references sent in one request

def files(paths):
    out = []
    for p in map(pathlib.Path, paths or []):
        out += sorted(f for f in p.iterdir() if f.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}) if p.is_dir() else [p]
    return out

def uri(path):
    mime = mimetypes.guess_type(str(path))[0] or "image/png"
    return f"data:{mime};base64," + base64.b64encode(pathlib.Path(path).read_bytes()).decode()

def call(url, body=None):
    req = urllib.request.Request(url, json.dumps(body).encode() if body else None,
        {"Authorization": "Key " + os.environ["FAL_KEY"], "Content-Type": "application/json"})
    try:
        return json.load(urllib.request.urlopen(req))
    except urllib.error.HTTPError as e:
        sys.exit(f"fal error {e.code}: {e.read().decode()[:500]}")

def label(style, subject, layout):
    """Tell the model what each picture is for, by number."""
    text, i = [], 1
    for refs, job in ((style, "STYLE only: copy the line, shape, color, texture and level of detail. Do not copy what is pictured."),
                      (subject, "SUBJECT: keep this exact character or object recognisable, redrawn in the style."),
                      (layout, "LAYOUT only: copy the composition and spacing, nothing else.")):
        if refs:
            text.append(f"Image {i}: {job}" if len(refs) == 1 else f"Images {i} to {i + len(refs) - 1}: {job}")
            i += len(refs)
    return "\n".join(text)

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("kind", choices=["image", "cutout", "3d", "loop"])
    a.add_argument("out"); a.add_argument("args", nargs="+")
    for role in ("style", "subject", "layout"):
        a.add_argument("--" + role, nargs="+")
    a.add_argument("--ratio", default="1:1"); a.add_argument("--n", type=int, default=1, choices=range(1, 5))
    a.add_argument("--dry-run", action="store_true")
    o = a.parse_args()

    if o.kind == "image":
        style, subject, layout = files(o.style), files(o.subject), files(o.layout)
        room = LIMIT - len(subject) - len(layout)
        if len(style) > room > 0:  # keep an even spread instead of only the first few
            style = [style[i * len(style) // room] for i in range(room)]
        refs = style + subject + layout
        if not refs or len(refs) > LIMIT:
            a.error(f"send 1 to {LIMIT} references, got {len(refs)}")
        prompt = label(style, subject, layout) + "\n\nMake: " + o.args[0]
        model, find = "fal-ai/nano-banana-pro/edit", lambda r: [i["url"] for i in r["images"]]
        body = {"prompt": prompt, "image_urls": refs, "aspect_ratio": o.ratio, "output_format": "png", "num_images": o.n}
    elif o.kind == "cutout":
        model, find = "fal-ai/birefnet/v2", lambda r: [r["image"]["url"]]
        body = {"image_url": o.args[0], "output_format": "png"}
    elif o.kind == "3d":
        model, find = "fal-ai/trellis-2", lambda r: [r["model_glb"]["url"]]
        body = {"image_url": o.args[0], "decimation_target": 100000}
    else:
        if len(o.args) < 2:
            a.error('loop needs an image and a motion prompt')
        model, find = "fal-ai/kling-video/v2.5-turbo/pro/image-to-video", lambda r: [r["video"]["url"]]
        body = {"prompt": o.args[1], "image_url": o.args[0], "tail_image_url": o.args[0], "duration": "5"}

    if o.dry_run:
        print(model); print(json.dumps(body, indent=2, default=str)); return
    for k, v in body.items():
        if k == "image_urls": body[k] = [uri(r) for r in v]
        elif k in ("image_url", "tail_image_url"): body[k] = uri(v)
    job = call("https://queue.fal.run/" + os.environ.get("FAL_MODEL", model), body)
    while call(job["status_url"])["status"] != "COMPLETED":
        time.sleep(2)
    out = pathlib.Path(o.out)
    for i, url in enumerate(find(call(job["response_url"]))):
        dest = out if o.n == 1 else out.with_name(f"{out.stem}-{i + 1}{out.suffix}")
        urllib.request.urlretrieve(url, dest); print("saved", dest)

if __name__ == "__main__":
    main()
