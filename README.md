# Thursday 3 December 2026 — The World on One Page

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/Destro82d/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/Destro82d/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

One image that sums up the world's news of Thursday 3 December 2026,
entered in the make.fun contest `news-image-20261203`.

## The poster

The poster (`poster.png`, 1024×1024) is a broadsheet front page drawn
entirely in code. It names its day in a huge serif headline, leads with
the day's three biggest stories — Hormuz risk rising while Brent
falls 2.5% as US stocks build, November crossing the 2°C heat mark,
and the Kyiv mall strike that killed four as Germany summons the
envoy — and then works through ten more drawn features, a numbered
world map, and 27 one-line briefs: 40 dated stories across 9 regions
in all.

Faithfulness is built into the layout. Every feature carries a
confidence badge (OFFICIAL, CONFIRMED, REPORTED, or CLAIM), claims
stay claims — the Hormuz tanker account and the Russian drone count
are badged and attributed, never stated as fact — and a DATE CHECK box
lists the near-miss stories that belong to earlier days so nothing
from Tuesday or Wednesday sneaks in as Thursday news. A UTC timeline,
a "By the numbers" band, and a press time of Fri 4 Dec 2026 keep the
page honest: a complete Thursday 3 Dec in every time zone.

## The thirteen features

1. Hormuz risk rises but Brent falls 2.5% as US stocks build
2. Kim wraps first state visit to China since 1982; Xi pledges firm support
3. Kyiv mall strike kills four; fifth death in morning attacks
4. Parliament passes women's quota bills; Lok Sabha to grow to 850
5. Huang concedes Nvidia chips smuggled to China; senators vow wider probe
6. November first month 2°C above pre-industrial, WMO warns
7. Eisenkot back on track as Bennett's partners break with him
8. Europa Clipper swings past Earth toward Jupiter
9. Nepal declares 3,915 flood missing dead; toll reaches 5,366
10. 224 missing feared dead after migrant boat reaches Mauritania
11. Sindarov holds Gukesh to draw, leads 5-3 with six to play
12. Bitcoin falls 12% to $52,000 as encryption warning lifts cyber stocks
13. Houthi missile debris hits Riyadh tower, injuring four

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
