# Clarity

A free dyslexia-friendly typeface, drawn from scratch.

Created by APEXX MICROCODE

## Why Clarity exists

Clarity was built for readers who find ordinary fonts hard work, including readers with dyslexia. It was first drawn for the Autastic app, to do the jobs a dyslexia-friendly font has to do, in its own way, with no outside font service involved. It is released here free for anyone to download and use.

## How it is designed

- Weighted bottoms: strokes grow heavier toward the baseline, and bowl bottoms are heavier than bowl tops, so letters sit on the line instead of flipping or spinning.
- No mirrored pairs: b and d, p and q are not mirror images of each other. Each look-alike carries its own marker. The b has a heavy foot, the d has a top flag, the p has a foot on its descender, and the q has a tail flick.
- Distinct look-alikes beyond the mirror pairs: capital I has full bars, lowercase l has a foot only, the digit 1 has a flag and a heavy base, and 0 is narrow with a slash while O is wide and plain.
- Wide, open shapes: big counters and generous spacing built into every letter, so characters stay separate at small sizes.
- Straight stems: no rightward lean in the verticals, so letters do not drift.

## What is in this repo

- `fonts/Clarity-Regular.ttf` and `fonts/Clarity-Bold.ttf` for installing on a computer or phone.
- `fonts/Clarity-Regular.woff2` and `fonts/Clarity-Bold.woff2` for use on the web.
- `source/make_font.py` is the full source. The font is drawn in code with fontTools; run the script to rebuild the TTF and WOFF2 files.
- `LICENSE` is the SIL Open Font License 1.1.

Character set: basic Latin letters, digits, and common punctuation, 102 glyphs per weight. Weights: Regular (400) and Bold (700).

## Install

- Windows: download the TTF files, right click each one, choose Install.
- Mac: download the TTF files, double click each one, choose Install Font.
- Linux: copy the TTF files into `~/.local/share/fonts` and refresh the font cache.
- Web: use the WOFF2 files with `@font-face`:

```css
@font-face {
  font-family: "Clarity";
  src: url("Clarity-Regular.woff2") format("woff2");
  font-weight: 400;
}
@font-face {
  font-family: "Clarity";
  src: url("Clarity-Bold.woff2") format("woff2");
  font-weight: 700;
}
```

## License

Clarity is free. Use it in personal and commercial work, bundle it, and modify it under the SIL Open Font License 1.1 (see `LICENSE`). The name Clarity is a Reserved Font Name under that license: modified versions need a different name.

Created by APEXX MICROCODE
