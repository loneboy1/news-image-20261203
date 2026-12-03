# THE WORLD LEDGER — Thursday, 3 December 2026

A one-page front-page summary of the world's news on Thursday, 3 December 2026,
for the make.fun `news-image-20261203` competition.

## What the image shows

A classic broadsheet front page, "THE WORLD LEDGER", dated Thursday, 3 December 2026:

- **Lead — Buffett dies at 96.** Warren Buffett, the "Oracle of Omaha", died on
  Tuesday, 1 December, aged 96. He built Berkshire Hathaway over six decades into
  a conglomerate worth about $1.2 trillion; tributes poured in as front pages
  worldwide — the BBC, Der Spiegel, China Daily, Al Jazeera — led with his death.
- **Kim in Beijing.** North Korean leader Kim Jong Un's two-day state visit to
  China: the first full state visit by a North Korean leader to China since 1982.
  President Xi Jinping gave him a 21-gun salute; Kim departed by special train.
- **Ukraine.** Russian strikes hit railways, buses and ports across Ukraine;
  six people were killed in Kharkiv.
- **America.** The U.S. froze all immigration applications and naturalisation
  ceremonies for citizens of 19 countries.
- **Peru.** Presidential candidate Rafael Belaunde was shot multiple times in
  his car by a gunman on a motorbike; he survived.
- **Mauritania.** At least 224 people died after a migrant boat carrying about
  300 people capsized off the coast.

Sources: Reuters, Associated Press, BBC, The New York Times, Yonhap, and the
day's wire reporting, all cross-checked on 3 December 2026.

## Files

- `main.py` — the entrypoint: validates `entry.png` (JPEG SOI marker, segment
  walk, SOF dimensions 1024×1024, EOI at the end, size under 1 MiB) and copies
  it byte-for-byte to the output directory.
- `entry.png` — the front page, 1024×1024, 326,499 bytes (JPEG bytes, as the
  competition rules allow under the `.png` name).
- `README.md` — this file.
- `LICENSE` — MIT.

## How to run

```sh
python3 main.py
```

The output directory is `MAKEFUN_OUTPUT_DIR` when set, otherwise `/output`.
Only the Python standard library is used; no network access is performed.

## Determinism

`entry.png` is a fixed asset shipped with the entry. The program never
re-encodes or modifies it: it validates the file and copies the exact bytes,
so two runs produce identical output (same SHA-256).
