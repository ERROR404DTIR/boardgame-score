# Boardgame Score

A small local scorebook for tabletop sessions. Player lists and round history stay in a portable JSON file; standings and CSV exports are generated on demand.

![Score bars](assets/activity.svg)

## Features
- Multiple players and unlimited rounds
- Integer score validation and duplicate-player protection
- Deterministic standings and CSV round-history export
- No packages, network access or account

## Run (Python 3.9+)
```bash
python3 main.py add-player Ada
python3 main.py add-player Lin
python3 main.py round Ada=12 Lin=8
python3 main.py show
python3 main.py export session.csv
python3 main.py self-test
```
Use `--file games/catan.json` before the command to maintain separate game files.

## Data
The JSON file stores player names and an array of round maps. Back it up like any other local document. CSV export includes one row per player per round.

## License
MIT. See [LICENSE](LICENSE).
