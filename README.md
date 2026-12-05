# Boardgame Score

A tiny scorebook for tabletop sessions. It keeps player names and round-by-round points in one readable JSON file, calculates standings, and exports the raw round history to CSV.

![Scoreboard activity](assets/activity.svg)

## Features
- Multiple players and unlimited rounds
- Exact per-round validation: every player must have one integer score
- Stable standings with deterministic tie ordering
- Portable JSON storage and CSV history export
- No third-party packages, network access or account

## Run
Requires Python 3.9+.

```bash
python3 main.py add-player Ada
python3 main.py add-player Lin
python3 main.py round Ada=12 Lin=8
python3 main.py show
python3 main.py export session.csv
``

Use `--file path/to/game.json` before the command to keep separate scorebooks:

```bash
python3 main.py --file games/catan.json show
``

## Validation
```bash
python3 main.py self-test
``

The self-test checks the standings calculation. Invalid players, duplicate entries, missing scores and non-integer points are rejected without changing the scorebook.

## Data format
The JSON file contains a `players` array and a `rounds` array. Each round maps player names to integer points. Keep it in version control or copy it as a backup.

## License
MIT. See [LICENSE](LICENSE).
