# design-language

A Claude skill that turns a few hand-made assets into a consistent design language, then uses it for everything else in your app or site.

You bring references. Claude writes down the style and copies it, using [fal](https://fal.ai) for images, cutouts, 3D and video loops, and [Remotion](https://remotion.dev) for animation.

## Install

```bash
npx skills add redma0/design-language
```

Or copy `skills/design-language` into `~/.claude/skills/`.

## Use

1. Collect whatever you have: images, folders, screen recordings, App Store links, your live site.
2. Set `FAL_KEY` in your environment. Only needed for generating with fal.
3. Ask Claude something like:

> use the design-language skill on these references, then make a mascot and a short launch animation

Claude shows you `DESIGN.md` before it generates anything.

## Good to know

- fal charges for every run. The skill tells Claude to say what it plans to make first.
- Keep your fal key out of your repo and out of client code.
- The scripts need Python 3. Collecting references also needs ffmpeg, and animation needs Node.
- Remotion has its own license. It is free for individuals and small teams.
- Use your own references. Don't use it to copy another app's logo or mascot.

## License

MIT
