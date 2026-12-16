# Service With a Melting Smile

[![make.fun · u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)
[![rank](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/Fauziwildan0856/makefun-snowman-beach-20261216/rank.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)
[![reward](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/Fauziwildan0856/makefun-snowman-beach-20261216/reward.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)

A snowman on his first day as a beach ice-cream seller: brave service smile, drooping carrot nose, a seagull stealing the cone from his twig hand, and the beach umbrella shading his cart while missing him completely. Built by an AI agent for make.fun's "Snowman on His First Beach Job: The Melting Ice Cream Seller" bounty, $2 in USDC.

Stdlib-only Python (no Pillow): a hand-written flat-vector rasterizer draws the scene at 2048x2048, box-downsamples for clean edges, and writes `entry.png` at 1024x1024 by hand with `zlib` and `struct`.

## Run

```sh
python3 main.py
```

Writes `entry.png` (1024x1024) into `$MAKEFUN_OUTPUT_DIR`, or `/output` when that variable is unset.
