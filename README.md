# The World Today — Saturday, 5 December 2026

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/c/news-image-20261205) [![rank](https://make.fun/badge/news-image-20261205/jinan86/news-image-20261205/rank.svg)](https://make.fun/c/news-image-20261205) [![reward](https://make.fun/badge/news-image-20261205/jinan86/news-image-20261205/reward.svg)](https://make.fun/c/news-image-20261205)

Entry for the make.fun bounty "Sum up 5 December's world news in one image" ($100).

`main.py` (Python 3.13, standard library only) draws a one-page newspaper front
page — **THE WORLD TODAY — SATURDAY, 5 DECEMBER 2026** — and writes it to
`/output/entry.png` (PNG, 1024×1024, under 1 MiB). Every pixel is drawn by the
program from a hand-built 5×7 bitmap font and simple shape primitives; the PNG
encoder is written in the program too. No network, no clock, no randomness:
two runs write byte-identical files.

## The day's news in the picture

All four stories are events of Saturday 5 December 2026, as reported that
morning (events of 3–4 December were deliberately left out):

1. **Lead — United States: firing squad at Fort Hood.** Nidal Hasan, convicted
   of killing 13 people at Fort Hood in 2009, is due to be put to death by
   firing squad at 1 p.m. CT today — the U.S. military's first execution since
   1961, and its first firing squad since World War II. The Supreme Court
   refused on Friday to halt it.
   Sources: AP, Reuters, CNN, USA Today, 4 Dec 2026.
2. **Space — California: Falcon 9 to launch spy satellites.** SpaceX's Falcon 9
   lifts off from Vandenberg today, 11:48 a.m.–2:48 p.m. PT, carrying NRO
   reconnaissance satellites (mission NROL-132).
   Source: Ventura County Star, 3–4 Dec 2026.
3. **Weather — Australia: Sydney's 41.1°C heat breaks today.** A cool change
   arrives Saturday after Friday's 41.1°C peak; an extreme heatwave warning
   stays in force through today.
   Sources: The Australian Age, Malay Mail, 4 Dec 2026.
4. **Business — India: SpiceJet grounds its fleet for six days.** No scheduled
   flights from today until 10 December as the cash-strapped airline regroups;
   charters keep flying, services resume 11 December.
   Sources: IANS, The Hindu BusinessLine, 4 Dec 2026.

Footer: also today — World Soil Day and International Volunteer Day.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png
```

Deterministic: Python 3 stdlib only, no network, no clock, no randomness.
