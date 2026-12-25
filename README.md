# design-language

A Claude skill that turns a few hand-made assets into a consistent design language, then uses it for everything else in your app or site.

You design the first few pieces. Claude writes down the style and copies it, using [fal](https://fal.ai) to generate new assets from your references.

## Install

```bash
npx skills add redma0/design-language
```

Or copy `skills/design-language` into `~/.claude/skills/`.

## Use

1. Put 3 to 6 pieces you made or picked in `design/references/`: a screen, an illustration or mascot, and a small element like a button or icon.
2. Set `FAL_KEY` in your environment. Only needed for generating images.
3. Ask Claude something like:

> use the design-language skill to write DESIGN.md from my references, then make an empty state illustration

Claude shows you `DESIGN.md` before it generates anything.

## Good to know

- fal charges for each image. The skill tells Claude to say how many it plans to make first.
- Keep your fal key out of your repo and out of client code.
- The image script needs Python 3 and nothing else.
- Use your own references. Don't use it to copy another app's logo or mascot.

## License

MIT
