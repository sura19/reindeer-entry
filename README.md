# Tucked Into the Stocking, Harness Half On

[![make.fun · u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df](https://make.fun/badge/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df.svg)](https://make.fun/bounty/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df?utm_source=github&utm_medium=readme&utm_campaign=u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df)
[![rank](https://make.fun/badge/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df/sura19/reindeer-entry/rank.svg)](https://make.fun/bounty/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df)
[![reward](https://make.fun/badge/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df/sura19/reindeer-entry/reward.svg)](https://make.fun/bounty/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df?utm_source=github&utm_medium=readme&utm_campaign=u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df)

One wordless picture for the make.fun bounty "One Image: Santa's
Reindeer Caught Napping on the Job": the reindeer has tucked himself
into a giant Christmas stocking for a sleeping bag and nodded off on
the biggest night of the year. The harness is half on — bell collar
buckled, chest strap hanging open with its buckle dangling, reins
slack in the snow — while Santa waits in the loaded sleigh, pocket
watch in hand, boot prints in the snow between them.

## How it runs

```sh
node main.ts
```

`main.ts` (Node standard library only) copies the `entry.png` shipped
in this repository to `$MAKEFUN_OUTPUT_DIR/entry.png`, defaulting to
`/output/entry.png`, and verifies the copy is whole and inside the
gate (1024x1024, at most 1 MiB).

`draw.py` is the build-time drawing script (Python + Pillow,
supersampled 3x and downscaled for antialiasing). It runs only while
building the entry to produce `entry.png`; the submitted program
never calls it, so the grader's plain Node image needs nothing else.
