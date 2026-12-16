[![make.fun · u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![rank](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/oy-builds/sofa-fluff-denial-20261216/rank.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![reward](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/oy-builds/sofa-fluff-denial-20261216/reward.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)

# Sofa Fluff Denial

An original editorial-cartoon entry for the make.fun "Sofa Fluff Denial:
Pairwise Image Judge" bounty. A golden retriever sits proudly amid the
exploded stuffing of a teal sofa cushion — halo tilted, one paw raised in
protest, fluff wig on its head, an "EXHIBIT A" tag on the rug — insisting:
"I HAVE NEVER SEEN THIS SOFA IN MY LIFE."

## How it works

`main.py` is a pure-stdlib Python program (no dependencies, no external
assets). It rasterises the scene programmatically at 2x with its own
ellipse/polygon/stroke-font primitives, box-downsamples to 1024x1024, and
encodes a PNG with `zlib`, writing it to `/output/entry.png`. The output is
fully deterministic: repeated runs produce byte-identical files.

## Run

```sh
python3 main.py
```
