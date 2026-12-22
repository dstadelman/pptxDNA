# pptxDNA

Learn to make great presentations by copying great presentations.

Every great presentation is a sales pitch: the world changed, here is what's at stake, here is where we could be, here is how we get there, and here is why to believe it.

- [docs/practice.md](docs/practice.md): how to practice. **Start here.**
- [docs/core.md](docs/core.md): the five beats and the checks
- [docs/blueprints/zuora.md](docs/blueprints/zuora.md): the first deck to copy
- [docs/layouts.md](docs/layouts.md): names for slide layouts and jobs
- [docs/deck-types/](docs/deck-types/): extra rules for particular audiences

## Compare your deck

Export it as a PDF into a folder, for example `decks/`, which git ignores.

```
pip install -r requirements.txt
python scripts/measure_pdf.py decks out/mine
python scripts/compare.py out/mine docs/blueprints/zuora.json
```

This also writes a contact sheet to `out/mine/sheets/`, so you or an agent can see the whole deck at once.

## Status

Early and experimental. Code measures words, sizes, colour and change. An agent reads the story. Nothing here measures a real audience.
The other scripts are the research behind this: collecting, tagging and scoring decks.
