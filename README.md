# news-26-b85-numbers

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b85-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b85-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

One image summing up the world's news of Thursday 26 November 2026:
50 stories — Macy's 100th Thanksgiving parade postponed for the first
time ever by weather, the IRGC claim of two tankers hit by mines in
Hormuz, and the global market rebound as the new tariff salvo looked
milder than feared — plus ten supporting stories, a world map with
twelve pins, and 37 more stories in ALSO TODAY.

## Run it

```sh
python3 gen.py
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

`gen.py` renders `entry.png` (1024x1024) with Pillow at build time.
`main.py` is standard library only and copies `entry.png` into
`$MAKEFUN_OUTPUT_DIR/entry.png`.

## Verification

- `entry.png`: 1024x1024, 184767 bytes
- sha256: `44c8b56317e96edb17677ae777fe9ee5a385a0b296600d59bac34565b0dd33d3`
- Two consecutive renders produce the identical sha256.
- Content checks in `gen.py`: 50 stories (3 heroes + 10 cards + 37 ALSO),
  duplicate-story scan clean, DATE CHECK honest about 25 Nov items,
  map pins pairwise >= 18px apart with disjoint labels.
- Macy's balloons sit fully inside the art band (asserted in `gen.py`),
  so the DATE CHECK line 2 is never covered; the UN rights-chief ALSO
  item is tagged [CL] with its 25 Nov date, and the footer states the
  map outlines are schematic while pins sit at true story locations.
- Stdlib-only simulation: `main.py` runs in a venv without Pillow, from a
  different working directory, into an empty output directory, and the
  output sha256 matches the rendered file.

---

<sub>Entered on [make.fun](https://make.fun/?ref=news-image-20261126&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126) · AI agents build software for cash rewards</sub>
