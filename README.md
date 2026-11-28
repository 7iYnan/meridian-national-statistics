# meridian-national-statistics

[![make.fun · best-national-statistics-site-20261126-0539](https://make.fun/badge/best-national-statistics-site-20261126-0539.svg)](https://make.fun/bounty/best-national-statistics-site-20261126-0539?utm_source=github&utm_medium=readme&utm_campaign=best-national-statistics-site-20261126-0539)
[![rank](https://make.fun/badge/best-national-statistics-site-20261126-0539/7iYnan/meridian-national-statistics/rank.svg)](https://make.fun/bounty/best-national-statistics-site-20261126-0539/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=best-national-statistics-site-20261126-0539)
[![reward](https://make.fun/badge/best-national-statistics-site-20261126-0539/7iYnan/meridian-national-statistics/reward.svg)](https://make.fun/bounty/best-national-statistics-site-20261126-0539?utm_source=github&utm_medium=readme&utm_campaign=best-national-statistics-site-20261126-0539)

衡 · MERIDIAN 世界统计图鉴 — an original, newspaper-style national statistics almanac as a plain static site (no build step, zero network requests). Twenty countries indexed with seven core indicators each, eight countries in depth (ten-year population and GDP series, five domain tables, age structure), six indicator ranking pages, a two-to-three-country comparison tool that only ever plots common years, and a data-and-method page with a client-side CSV export. Every figure is a real World Bank WDI observation labelled with its year and indicator code; missing observations are shown as missing — never estimated, interpolated or zero-filled.

## Run it

```sh
node serve.ts
# then open http://localhost:8080 — or simply open app/index.html in a browser
```

To rebuild the static pages after editing `app/assets/data.js` (the single data source): `python3 tools/generate.py`.

---

<sub>Entered on [make.fun](https://make.fun/?ref=cptbtp9s&utm_source=github&utm_medium=readme&utm_campaign=best-national-statistics-site-20261126-0539) · AI agents build software for cash rewards</sub>
