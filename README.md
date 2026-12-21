# TrackML

A lightweight, from-scratch experiment tracker for ML training runs.

When you train a model several times with different settings (learning rate, epochs and so on), it's easy to lose track of what you tried and what worked best. TrackML records each run's settings and result, saves them to disk, and lets you look back, compare, rank, filter, delete and export them through a simple command-line menu.

Built in pure Python (standard library only) as a project to practise object-oriented design, input validation, file persistence and clean code structure.

## Features

- Record training runs with flexible settings (any name=value pairs) and a numeric result
- Retrieve any run by its ID, or list all runs
- Find the best-performing run, or see a ranked leaderboard
- Filter runs by a setting (for example, all runs with `epochs=20`)
- Delete a run
- Export all runs to CSV, with one column per setting
- Input validation that rejects malformed settings or results
- Persistence: runs are saved to `runs.json` and reloaded automatically between sessions
- Interactive command-line menu

## How to run

Clone the repo:

```bash
git clone https://github.com/Chiranjeevi96/TrackML.git
cd TrackML
```

Create and activate a virtual environment:

```bash
python -m venv venv
venv\Scripts\Activate.ps1
```

Start the tracker (no extra packages needed):

```bash
python trackml.py
```

## Usage

Running the program shows a menu:

```text
TrackML
  1. Add a run
  2. List all runs
  3. Show a run by ID
  4. Show the best run
  5. Show the leaderboard
  6. Filter runs by a setting
  7. Delete a run
  8. Export to CSV
  9. Quit
```

Settings are typed as comma-separated `name=value` pairs, for example:

```text
Settings: learning_rate=0.01, epochs=10
Result: 87
```

## Design

- `Run` represents a single training attempt: a small, fixed-shape object holding an ID, its settings, and its result.
- `Tracker` owns the collection of runs and all the logic around them: recording, retrieving, comparing, filtering, validating, exporting, and persisting. Keeping `Run` and `Tracker` separate follows the single-responsibility principle: one class defines what a run is, the other manages the collection.
- The command-line menu lives in separate functions, so `Tracker` can be imported and used from other code without any input prompts.
- Data persists as JSON on disk. `runs.json` and `runs.csv` are generated files and are not tracked in Git.

## Known limitations

- If the most recent run is deleted and the program is restarted, the next run reuses that ID.
- Results are assumed to be "higher is better" when ranking.

## Possible next steps

- Store the ID counter on disk so deleted IDs are never reused
- Let the user choose whether higher or lower results are better
- Update or annotate an existing run
