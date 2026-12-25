import React from "react";
import { AbsoluteFill, Composition, Img, Sequence, interpolate, random, registerRoot,
  spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import defaults from "../props.json";

// Everything visual comes from props.json, which should match DESIGN.md.
const WORD = 14, HERO = 75, STICKERS = 80, OUTRO = 70;
const length = (p) => p.words.length * WORD + HERO + STICKERS + OUTRO;

// Hand-made feel: hold poses at a low frame rate and nudge them a little each step.
const useBoil = (seed, stepFps, amount = 1) => {
  const { fps } = useVideoConfig();
  const step = Math.floor(useCurrentFrame() / (fps / stepFps));
  const r = (k) => (random(`${seed}-${k}-${step}`) - 0.5) * 2 * amount;
  return `translate(${r("x") * 5}px, ${r("y") * 5}px) rotate(${r("r") * 1.6}deg)`;
};

const usePop = (delay = 0) => {
  const { fps } = useVideoConfig();
  return spring({ frame: useCurrentFrame() - delay, fps, config: { damping: 9, stiffness: 190, mass: 0.6 } });
};

const Fill = ({ color, children }) => (
  <AbsoluteFill style={{ backgroundColor: color, alignItems: "center", justifyContent: "center" }}>{children}</AbsoluteFill>
);

const Type = ({ text, size, color, font, seed, stepFps }) => {
  const { width } = useVideoConfig();
  const fit = Math.min(size, (width * 1.75) / text.length);
  return (
    <div style={{ transform: useBoil(seed, stepFps, 0.5) }}>
      <div style={{ fontFamily: font, fontWeight: 900, fontSize: fit, lineHeight: 0.98, color,
        transform: "scaleY(1.35)", whiteSpace: "nowrap" }}>{text}</div>
    </div>
  );
};

const Word = ({ p, text, i }) => {
  const s = usePop();
  const flip = i % 2 === 1;
  return (
    <Fill color={flip ? p.ink : p.bg}>
      <div style={{ transform: `scale(${interpolate(s, [0, 1], [1.9, 1])})` }}>
        <Type text={text} size={460} color={flip ? p.bg : p.ink} font={p.font} seed={text} stepFps={p.stepFps} />
      </div>
    </Fill>
  );
};

const Hero = ({ p }) => {
  const f = useCurrentFrame();
  const s = usePop();
  const land = usePop(9);
  const out = interpolate(f, [HERO - 9, HERO], [0, 1300], { extrapolateLeft: "clamp" });
  const y = interpolate(s, [0, 1], [-1300, 0]);
  const squash = f < 9 ? 1.12 : interpolate(land, [0, 1], [0.72, 1]);
  return (
    <Fill color={p.bg}>
      <div style={{ transform: `translate(${out}px, ${y}px) scale(${2 - squash}, ${squash})`, transformOrigin: "50% 90%" }}>
        <Img src={staticFile(p.hero)} style={{ width: 900, transform: useBoil("hero", p.stepFps) }} />
      </div>
    </Fill>
  );
};

const Sticker = ({ p, src, i, n }) => {
  const s = usePop(i * 5);
  const boil = useBoil(src, p.stepFps, 1.3);
  const cols = 2, rows = Math.ceil(n / cols);
  return (
    <div style={{ position: "absolute", left: `${((i % cols) + 0.5) * (100 / cols)}%`,
      top: `${(Math.floor(i / cols) + 0.5) * (84 / rows) + 8}%`,
      transform: `translate(-50%, -50%) scale(${s}) rotate(${interpolate(s, [0, 1], [i % 2 ? 80 : -80, 0])}deg)` }}>
      <Img src={staticFile(src)} style={{ width: 430, transform: boil }} />
    </div>
  );
};

const Outro = ({ p }) => (
  <Fill color={p.ink}>
    {p.outro.map((t, i) => <OutroLine key={t} p={p} t={t} i={i} />)}
  </Fill>
);
const OutroLine = ({ p, t, i }) => {
  const s = usePop(i * 7);
  return (
    <div style={{ transform: `translateX(${interpolate(s, [0, 1], [i % 2 ? 1300 : -1300, 0])}px)`, margin: "44px 0" }}>
      <Type text={t} size={330} color={i % 2 ? p.paper : p.bg} font={p.font} seed={t} stepFps={p.stepFps} />
    </div>
  );
};

const Promo = (p) => {
  const intro = p.words.length * WORD;
  return (
    <AbsoluteFill style={{ backgroundColor: p.bg }}>
      {p.words.map((w, i) => (
        <Sequence key={w} from={i * WORD} durationInFrames={WORD}><Word p={p} text={w} i={i} /></Sequence>
      ))}
      <Sequence from={intro} durationInFrames={HERO}><Hero p={p} /></Sequence>
      <Sequence from={intro + HERO} durationInFrames={STICKERS}>
        <Fill color={p.bg}>{p.stickers.map((s, i) => <Sticker key={s} p={p} src={s} i={i} n={p.stickers.length} />)}</Fill>
      </Sequence>
      <Sequence from={intro + HERO + STICKERS} durationInFrames={OUTRO}><Outro p={p} /></Sequence>
    </AbsoluteFill>
  );
};

registerRoot(() => (
  <Composition id="Promo" component={Promo} fps={30} width={1080} height={1350} defaultProps={defaults}
    durationInFrames={length(defaults)} calculateMetadata={({ props }) => ({ durationInFrames: length(props) })} />
));
