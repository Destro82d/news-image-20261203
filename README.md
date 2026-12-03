# Thursday 3 December 2026 — The World on One Page

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/Destro82d/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/Destro82d/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

One image that sums up the world's news of Thursday 3 December 2026,
entered in the make.fun contest `news-image-20261203`.

## The poster

The poster (`poster.png`, 1024×1024) is a broadsheet front page drawn
entirely in code. It names its day in a huge serif headline, leads with
the day's three biggest stories — the Hormuz tanker mine claim and the
oil move that followed it, Kim Jong Un wrapping up his first state
visit to China, and the Kyiv mall strike on a third day of attacks —
and then works through ten more drawn features, a numbered world map,
and 27 one-line briefs: 40 dated stories across 8 regions in all.

Faithfulness is built into the layout. Every feature carries a
confidence badge (OFFICIAL, CONFIRMED, REPORTED, or CLAIM), claims
stay claims — the Hormuz tanker account and the Russian drone count
are badged and attributed, never stated as fact — and a DATE CHECK box
lists the near-miss stories that belong to earlier days so nothing
from Tuesday or Wednesday sneaks in as Thursday news. A UTC timeline,
a "By the numbers" band, and a press time of 13:50Z keep the page
honest about what was known when it went to press.

## The thirteen features

1. Iran says tanker hit Hormuz mine; oil rises for a third day
2. Kim wraps first state visit to China; Xi pledges firm support
3. Kyiv mall strike kills four on third day of attacks; Germany summons envoy
4. Parliament passes women's quota bills; Lok Sabha to grow to 850
5. Huang faces Senate after House clash over China chips
6. Kospi jumps 3.2% as Asia defies Wall Street chip slide
7. Eisenkot back on track as Bennett's partners break with him
8. Sudan welcomes UAE exit from Quad; Rubio pushes ceasefire
9. Nepal declares 3,915 flood missing dead; toll reaches 5,366
10. More than 100 feared dead after migrant boat reaches Mauritania
11. Sindarov leads champion Gukesh 4.5–2.5 as Game 8 begins
12. Bitcoin falls below $56,000 as quantum warning spreads
13. Boom and smoke in central Riyadh; cause unknown

Stories 14–40 run as one-line briefs under "Also on Thursday
3 December", each with its outlet named.

## How to run

```bash
python3 main.py
```

`main.py` (Python standard library only) checks the poster — PNG
signature, dimensions, size, and every chunk's checksum — and copies
it to `$MAKEFUN_OUTPUT_DIR/entry.png` (or `/output/entry.png` when the
variable is unset). Run it twice and the output is byte-identical.

To redraw the poster from scratch:

```bash
python3 render_poster.py
```

`render_poster.py` uses Pillow to draw every scene, chart, and line of
type as vector shapes and text; it writes `poster.png` beside itself
and prints its size and SHA-256.

## Referral

New to make.fun? Join with referral code `zg3mv6w3`.
