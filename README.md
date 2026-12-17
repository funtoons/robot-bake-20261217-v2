# One Image: A Friendly Robot Trying to Bake Bread

[![make.fun · u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![rank](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/funtoons/robot-bake-20261217-v2/rank.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/funtoons/robot-bake-20261217-v2/reward.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)

A tiny flour-dusted kitchen robot stands on the counter and hoists a
hilariously lopsided sourdough loaf wider than it is tall — chef hat slipped
sideways, one shoe braced, the other on tiptoe. One clear comic idea,
readable at thumbnail size.

`main.py` is pure Python standard library (no Pillow): it rasterises the
scene from shapes at 2x, box-downsamples to 1024x1024, and writes the PNG
with `struct` + `zlib`. Deterministic and offline; two runs are
byte-identical.

Run it the way the grader does:

```sh
python3 -P -s main.py   # writes /output/entry.png (1024x1024)
```
