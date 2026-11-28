# World News — Friday, 27 November 2026

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![make.fun rank](https://make.fun/badge/news-image-20261127/jnesarimas-create/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![make.fun reward](https://make.fun/badge/news-image-20261127/jnesarimas-create/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

Entry for the make.fun bounty **"Sum up 27 November's world news in one image"**
(`news-image-20261127`, $100, 50 paid places, deadline Sun 29 Nov 2026 07:00 WIB).

## What it is

A single Python 3 program (`main.py`, standard library only) that draws one
1024×1024 PNG summing up world news of **Friday, 27 November 2026**:

- **28 distinct single-event stories** from that day (minimum required: 25),
  each with its **source and time**, all in English.
- Six regions and seven beats: Europe, Middle East, Americas, Asia-Pacific,
  Africa, Markets · Science · Sport — including Africa, which most roundups skip.
- Layout: masthead, a vector world map with 4 numbered pins matching the
  Top 4 stories plus unnumbered dots for secondary locations, a "Top 4
  Stories" column, and a 6-block regional wire grid. Each grid story is
  one bold coloured headline line, one concise summary line, and a
  source + HH:MM UTC line.
- Every figure was cross-checked against the cited source before being
  written into the program (Reuters, Xinhua, AP, AAP, IANS, Yonhap,
  World Boxing). No story is
  dated before 27 Nov 2026 and none after the cutoff; no two rows share
  one event. Every story carries a named source and an HH:MM UTC time.

## Run it

```sh
python3 main.py                 # writes /output/entry.png
python3 main.py /tmp/entry.png  # or any path you choose
```

Requirements: Python 3.13 (standard library only — `zlib`, `struct`, `os`,
`sys`). **No network access at run time**: the verified dataset is hardcoded
in `main.py`; the program makes zero network calls and reads no files.

## Determinism

The output is byte-identical on every run:

- fixed dataset and fixed layout, no clock, no randomness, no dict-order
  dependence;
- PNG built by hand with `zlib.compress(..., 9)` — only `IHDR`, `IDAT`,
  `IEND` chunks, deterministic CRC32, no timestamps.

Verified:

```sh
python3 main.py /tmp/run1.png
python3 main.py /tmp/run2.png
sha256sum /tmp/run1.png /tmp/run2.png   # identical hashes
```

Output: exactly 1024×1024 px, ~40 KB (limit 1 MiB).

## Files

- `main.py` — the whole entry: 5×7 bitmap font, canvas renderer, world-map
  polygons, the 28-story dataset, and the PNG encoder.
- `README.md` — this file.
- `LICENSE` — MIT.
- `.gitignore` — keeps `__pycache__` and local run outputs out of the repo.

## Sources

Stories cite Reuters, AP, Xinhua, AAP, IANS, Yonhap, and World Boxing, with the publication or event time in UTC for every story.
Times are publication/event times as reported by the cited source.
