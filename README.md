# ckb-funding-tracker

Public ledger of every Spark Program and Community Fund DAO topic on talk.nervos.org: proposals, funding announcements, completion reports, terminations. Indexed from the Discourse API, classified by script, updated by CI. Nothing hand-maintained. UI in English and Chinese.

Live: https://thenotespublisher.github.io/ckb-funding-tracker/

## Why

Spark published 18 months of outcomes in prose (completion-report threads); the DAO's numbers live in one-off analysis posts. Both funds deserve a standing index anyone can re-run and audit.

Predecessor: Build-Union's Spark-funded [Grant-Tracking-Platform](https://github.com/Build-Union/Grant-Tracking-Platform) went dormant after Dec 2025. This picks the thread back up as a static, zero-backend, re-runnable ledger instead of a hosted dashboard.

## How

```
python scripts/fetch_topics.py   # rebuilds data/topics.json from the live API
```

Classification lives in one regex set in `scripts/fetch_topics.py`. Static site, vanilla JS, GitHub Pages.

## License

MIT
