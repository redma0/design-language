---
name: design-language
description: Turn hand-made references (images, folders, videos, App Store listings, websites) into a consistent design language, then use it for every new screen, icon, illustration, sticker, banner, 3D model or animation. Use when starting a design system for an app or site, generating on-brand assets with fal, or when UI looks generic or inconsistent.
---

# Design language

The user designs a few things by hand. You copy that style everywhere. You do not invent the style.

## 1. Collect references

More good references beat a longer prompt. Aim for 6 to 14, from as many of these as the user has:

- images or a whole folder of brand assets
- screen recordings and videos, which also show how things move
- App Store links and image links
- their live app or site: take screenshots yourself and save them as files
- existing code: read the colors, fonts and radii directly

`scripts/refs.py`, next to this file, turns the first three into images. It needs ffmpeg.

```bash
python3 scripts/refs.py --as style ./brand demo.mp4 "https://apps.apple.com/us/app/x/id123"
python3 scripts/refs.py --as subject mascot.png
```

Give each one a job: `style` is how it should look, `subject` is a character or product that must stay the same, `layout` is a composition to borrow. Open the board image it makes, drop weak or off-style pieces, and ask the user which 3 are the most "them".

At least one piece should be made by the user. If there is nothing at all, stop and ask. If references clash, ask which one wins.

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

Needs `FAL_KEY` in the environment. Never print it, commit it or put it in client code. Every run costs money, so say what you plan to make and get a yes first. `--dry-run` shows a request for free.

```bash
python3 scripts/gen.py image  hero.png "a rat riding a skateboard, side view" --style design/references/style --n 4
python3 scripts/gen.py cutout hero-cut.png hero.png
python3 scripts/gen.py 3d     hero.glb hero.png
python3 scripts/gen.py loop   hero.mp4 hero.png "tail flicks, body bobs, camera still"
```

How to avoid mid results:

1. Make 4 versions, look at all of them, and pick one. Never take the first by default. The 4 will be small variations, so for different ideas write different prompts.
2. Describe the shape, not just the subject: silhouette, proportions, what is exaggerated, what is left out. "A dog" gives you a stock dog.
3. Say exactly how edges and texture behave, and where. "Coarse spray bursting from one or two spots, other edges torn and chipped" works. "Spray paint style" does not.
4. Rule out the usual failures by name: not realistic, not soft, not evenly textured, no glow, no border, no text.
5. For a new character, add: "Do not reuse any animal, face or pose from the references."
6. Leave out references that are mostly photos, unless photos are the style.
7. Add the winner to the style references before making the next asset, so the set gets tighter.
8. Keep text out of images. Add it in code.

Check cutouts up close. They can lose loose texture such as splatter and leave background color behind. For flat one-color art, make it transparent from the color in code instead. Video loops can take over 10 minutes, so run them in the background.

## 4. Build UI

- Turn DESIGN.md into tokens. No hard-coded colors, sizes or radii in components.
- Reuse a component before making a new one.
- Put the signature where people will screenshot it: onboarding, first success, sharing, empty states. Keep settings and forms quiet.
- Respect reduced motion and keep text readable.

## 5. Make it move

Pick by where it will be seen:

| Where | Use |
| --- | --- |
| Buttons, transitions, small feedback | native springs in SwiftUI, or CSS |
| A one-off animation inside the app | Lottie |
| A character that reacts to taps or state | Rive. A person builds it in the Rive editor, you wire it up |
| Launch videos, social clips, article headers | Remotion, using the template in `remotion/` |
| A character that really moves | `gen.py loop`, then place the clip in Remotion |

For Remotion, copy `remotion/` into the project, put transparent PNGs in `public/`, and set colors, font, words and file names in `props.json` from DESIGN.md. Then:

```bash
npm i remotion @remotion/cli react react-dom
npm run render
```

The template is a starting point. Change the scenes to fit the brand instead of only swapping the colors. Remotion is free for individuals and small teams; larger companies should check its license.

Good motion:

- One big moment, then calm. Do not animate everything.
- Match the drawing. Rough art should move in held poses at 8 to 12 fps. Clean art should move smoothly.
- Overshoot, squash and hard cuts have energy. Slow fades do not.
- Render it, pull out about 12 frames and look at them. Fix cut-off text, stray pixels and empty frames.

## 6. Check before you say done

Put the new work next to the references and look at both:

1. Would someone think the same person made them?
2. Is the signature there?
3. Does it break a don't?
4. Could it belong to any other app? If so, it is too generic.

Fix or regenerate what fails, 3 tries at most, then show the user what is off. When they approve something better than a reference, offer to add it to the references.

Use other apps to learn why something works. Do not copy their logos, mascots or artwork.
