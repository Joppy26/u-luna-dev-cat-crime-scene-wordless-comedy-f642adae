# Cat Crime Scene: Wordless Comedy

[![make.fun](https://make.fun/badge/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae.svg)](https://make.fun/bounty/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae)
[![rank](https://make.fun/badge/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae/Joppy26/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae/rank.svg)](https://make.fun/bounty/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae)
[![reward](https://make.fun/badge/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae/Joppy26/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae/reward.svg)](https://make.fun/bounty/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae)

Bounty: https://make.fun/bounty/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae

A tiny deterministic program that renders one wordless comic illustration:
a proud orange tabby sitting beside an overturned flowerpot, spilled soil
and a sprawled plant at its side. The halo is tilted, the wide eyes look
up and away from the mess, and one raised paw is still covered in soil,
with a trail of paw prints leading straight from the pot to the suspect.
No caption, no lettering, no speech bubbles, no text anywhere in the image.

## Run

```bash
python3 main.py
```

This writes a 1024x1024 PNG to `/output/entry.png`, creating the parent
directory if needed. To write somewhere else, set `MAKEFUN_OUTPUT_DIR`:

```bash
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

Pure Python standard library only; the output is byte-identical on every run.
