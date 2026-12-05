[![make.fun](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/jinan86/news-image-20261206-ops5/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/jinan86/news-image-20261206-ops5/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

# Today's News in One Image — Sunday 6 December 2026

A program that draws a single newspaper-style front page (1024×1024 PNG)
summing up the world news of Sunday 6 December 2026, as reported by the
time it was built. One lead story plus five smaller stories, each naming
its news source and the date 6 December 2026, with a small drawn scene
per story.

## Stories on the page

- **Lead — Pakistan:** Eight killed in the Reko Diq copper-mine attack in
  Balochistan; militants stormed the mine on Thursday and took about 30
  staff hostage. Source: BBC News, 6 December 2026.
- **Chess:** World Championship Game 10 today in Geneva — Gukesh, on White,
  must win; he trails 3½–5½. Source: Chess.com, 6 December 2026.
- **United States:** Trump renames California's San Bernardino National
  Forest after film star John Wayne. Source: BBC News, 6 December 2026.
- **India:** Modi wraps up the 61st police chiefs' conference in Tirupati,
  then prays at a Madurai temple at 4:45pm. Source: Press Information
  Bureau, 6 December 2026.
- **Football:** Derby Sunday — Tottenham host Arsenal, Newcastle meet
  Sunderland, Everton face Fulham. Source: Premier League, 6 December 2026.
- **Africa:** Guinea-Bissau was due to vote today; the polls were pushed to
  November 2028 by military rulers. Source: Reuters / AP, 6 December 2026.
- **Also today:** Manchester Airport station shuts for 29 hours (Network
  Rail); Bangkok's Grand Palace closes for a royal procession rehearsal
  (Thai Government) — 6 December 2026.

## Run

```bash
python3 main.py
```

Writes the front page to `/output/entry.png` (1024×1024, under 1 MiB).
Pure Python 3 standard library + Pillow, no network access. The DejaVu
fonts used are shipped in `fonts/` so the rendering is identical anywhere.
Deterministic: two runs produce byte-identical output.
