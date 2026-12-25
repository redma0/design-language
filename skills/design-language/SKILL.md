---
name: design-language
description: Turn a few hand-made reference assets into a consistent design language, then use it for every new screen, icon, illustration, sticker or banner. Use when starting a design system for an app or site, generating on-brand assets with fal, or when UI looks generic or inconsistent.
---

# Design language

The user designs a few things by hand. You copy that style everywhere. You do not invent the style.

## 1. Get references first

Look in `design/references/`. You need 3 to 6 pieces the user made or picked: ideally one screen, one illustration or mascot, and one small element such as a button, icon or sticker.

If there are none, stop and ask for them. Do not make up a style to fill the gap. If the references clash, ask which one wins.

## 2. Write `design/DESIGN.md`

Open every reference and write down what you see, with exact values:

- **Idea**: one sentence on how it should feel.
- **Signature**: the 1 or 2 things people would recognise with the logo removed.
- **Color**: hex values and the job of each one. One main accent.
- **Type**: fonts, sizes, weights, casing.
- **Shape**: radii, stroke width, borders, shadows, texture.
- **Illustration**: line, shading, proportions, lighting, background.
- **Motion**: durations, easing, and which moments get a big animation.
- **Voice**: how buttons and headings talk, with 3 real examples.
- **Don'ts**: at least 5, specific to this style.

Mark guesses as guesses. Show the user and get a yes before going further. After that, this file is the source of truth: read it before any UI or asset work.

## 3. Generate assets with fal

Needs `FAL_KEY` in the environment. Never print it, commit it or put it in client code. Generations cost money, so say how many you plan to make first.

Always send the reference images, not just a text description. Save this as `design/gen.py`:

```python
import base64, json, mimetypes, os, sys, time, urllib.request
# python3 design/gen.py out.png 1:1 "prompt" ref1.png ref2.png
out, ratio, prompt, *refs = sys.argv[1:]
MODEL = os.environ.get("FAL_MODEL", "fal-ai/nano-banana-pro/edit")

def call(url, body=None):
    req = urllib.request.Request(url, json.dumps(body).encode() if body else None,
        {"Authorization": "Key " + os.environ["FAL_KEY"], "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req))

def uri(path):
    mime = mimetypes.guess_type(path)[0] or "image/png"
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()

job = call("https://queue.fal.run/" + MODEL, {"prompt": prompt, "image_urls": [uri(r) for r in refs],
    "aspect_ratio": ratio, "output_format": "png", "num_images": 1})
while call(job["status_url"])["status"] != "COMPLETED":
    time.sleep(2)
urllib.request.urlretrieve(call(job["response_url"])["images"][0]["url"], out)
print("saved", out)
```

Prompt shape:

> Match the style of the reference images exactly: [illustration, color and shape rules from DESIGN.md]. New subject: [one subject, one action]. Background: [exact value]. Do not copy the subjects in the references. No text.

Make one asset, check it, then do the rest. Use the same references for the whole batch. Add real text in code or a design tool, not in the image.

## 4. Build UI

- Turn DESIGN.md into tokens. No hard-coded colors, sizes or radii in components.
- Reuse a component before making a new one.
- Put the signature where people will screenshot it: onboarding, first success, sharing, empty states. Keep settings and forms quiet.
- Respect reduced motion and keep text readable.

## 5. Check before you say done

Put the new work next to the references and look at both:

1. Would someone think the same person made them?
2. Is the signature there?
3. Does it break a don't?
4. Could it belong to any other app? If so, it is too generic.

Fix or regenerate what fails, 3 tries at most, then show the user what is off. When they approve something better than a reference, offer to add it to the references.

Use other apps to learn why something works. Do not copy their logos, mascots or artwork.
