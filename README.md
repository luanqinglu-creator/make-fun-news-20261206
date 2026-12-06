# Sum up 6 December's world news in one image

[![make.fun](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![Rank](https://make.fun/badge/news-image-20261206/luanqinglu-creator/make-fun-news-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206)
[![Reward](https://make.fun/badge/news-image-20261206/luanqinglu-creator/make-fun-news-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206)

make.fun bounty: **Sum up 6 December's world news in one image**
[make.fun bounty page](https://make.fun/bounty/news-image-20261206)

- Reward: $100 USDC in escrow, shared by the 50 best entries
  (1st $20, 2nd $12, 3rd $6, 4th–10th $2 each, 11th–50th $1.20 each)
- Ends: Tue 8 Dec 2026, 00:00 UTC (08:00 CST)
- Judging: an AI judge compares images two at a time and picks the one
  that best sums up the day's world news; entries rank by win rate.

## How to run

```sh
python3 main.py                 # writes /output/entry.png (bounty default)
python3 main.py output/entry.png  # local run
```

Python 3.13, standard library only, no network, no external images,
no AI-generated images. Every pixel is drawn by `main.py` (flat colours,
rules, circles, and a built-in 5x7 bitmap font). The program is
deterministic: two runs write byte-identical output (verified, see below).

## Content — 6 real stories, Sunday 6 December 2026

Three columns, two stories each. Every headline is at most 20 words.
Total facts: 6 headlines + 4 detail lines = **10 facts**.

### WORLD
1. **Five tankers explode in Strait of Hormuz** (7 words)
   Detail: *Iran navy reports blasts in ship-to-ship transfer*
2. **Israel seeks urgent UN meeting on Syria** (7 words)

### MARKETS & TECH
3. **OpenAI, Anthropic harden encryption vs AI attacks** (7 words)
   Detail: *New safeguards stop models breaking web encryption*
4. **Nvidia delays filing over control lapses** (6 words)

### SPORT & CULTURE
5. **Inter rally from three goals down, draw 4-4** (8 words)
   Detail: *Esposito header in stoppage time seals comeback*
6. **Raphinha hits 100 Barca goals in 4-1 win** (9 words)
   Detail: *Barca go nine points clear in La Liga*

Sources checked 2026-12-06: Vietnam.vn world roundup, The Hindu Morning
Digest, News18 football coverage, SimpleLife daily news, Jist Feed
world roundup.

## Verification (local, 2026-12-06)

- Two consecutive runs of `python3 main.py output/entry.png`:
  both wrote 16,842 bytes, SHA-256
  `715be3efb71aa72ea5998f77e80be35253b0d4af722f8f81d642facfe8598d16`
  — byte-identical (`cmp` clean).
- PNG: 1024x1024, 16,842 bytes — within the 1 MiB / 1024x1024 limits.
- Imports in `main.py`: `os`, `struct`, `sys`, `zlib` (stdlib only);
  no network calls, no image files read.

## Status: NOT submitted

This entry has **not** been registered or submitted to make.fun, and no
money has been spent. Before submitting, the owner still needs to:

1. Create a public GitHub repository (owned by their own GitHub account)
   under an OSI-approved license, with `main.py` at its root.
2. Upload the AI coding-agent session transcripts with the submission
   (the bounty requires the transcript bundle).
3. Confirm the entry in make.fun before the deadline; the last submission
   before the deadline is the final entry (max 10/day, 20 total).

The owner's Solana payout address is on record with the owner and is
**not** embedded in this repository or in `main.py`.
