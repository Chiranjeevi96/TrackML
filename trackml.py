# TrackML - a lightweight experiment tracker for ML training runs

import csv
import json


class Run:
    """Represents a single training run: its ID, settings, and result."""

    def __init__(self, run_id, settings, results):
        self.run_id = run_id
        self.settings = settings
        self.results = results


class Tracker:
    """Manages a collection of training runs: recording, retrieving,
    comparing, filtering, exporting, and persisting them to disk."""

    def __init__(self, last_run_id=0):
        """Set up an empty run collection and load any previously saved runs."""
        self.runs = {}
        self.last_run_id = last_run_id
        self.load_from_file()

    def add_run(self, settings, results):
        """Validate and record a new run, auto-assigning it the next ID."""
        if not isinstance(settings, dict):
            raise TypeError("Settings must be a dictionary")
        if not isinstance(results, (int, float)):
            raise TypeError("Results must be a number")

        self.last_run_id += 1
        run = Run(self.last_run_id, settings, results)
        self.runs[run.run_id] = run
        self.save_to_file()
        return run

    def get_run(self, run_id):
        """Retrieve a single run by its ID, or None if it doesn't exist."""
        return self.runs.get(run_id)

    def delete_run(self, run_id):
        """Remove a run by ID. Return True if deleted, False if it didn't exist."""
        if run_id not in self.runs:
            return False
        del self.runs[run_id]
        self.save_to_file()
        return True

    def list_runs(self):
        """Return every recorded run as a list."""
        return list(self.runs.values())

    def get_best_run(self):
        """Return the run with the highest result, or None if no runs exist."""
        best = None
        for run in self.runs.values():
            if best is None or run.results > best.results:
                best = run
        return best

    def get_leaderboard(self):
        """Return all runs sorted from best to worst result."""
        return sorted(self.list_runs(), key=lambda run: run.results, reverse=True)

    def filter_runs(self, setting_name, value):
        """Return runs whose settings contain setting_name equal to value.

        Runs that don't have that setting at all are skipped."""
        return [
            run for run in self.runs.values()
            if setting_name in run.settings and run.settings[setting_name] == value
        ]

    def export_to_csv(self, filename="runs.csv"):
        """Write all runs to a CSV file, one row per run, one column per setting."""
        setting_names = sorted({name for run in self.runs.values() for name in run.settings})
        columns = ["run_id"] + setting_names + ["results"]
        with open(filename, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=columns)
            writer.writeheader()
            for run in self.runs.values():
                row = {"run_id": run.run_id, "results": run.results}
                row.update(run.settings)
                writer.writerow(row)
        return filename

    def save_to_file(self):
        """Write all runs to runs.json, converting each Run into a plain dict."""
        all_runs_as_dicts = {}
        for run in self.runs.values():
            all_runs_as_dicts[run.run_id] = {
                "id": run.run_id,
                "settings": run.settings,
                "results": run.results,
            }
        with open("runs.json", "w") as f:
            json.dump(all_runs_as_dicts, f)

    def load_from_file(self):
        """Load runs from runs.json into memory, if the file exists."""
        try:
            with open("runs.json", "r") as f:
                all_runs_as_dicts = json.load(f)
                for run_data in all_runs_as_dicts.values():
                    run = Run(run_data["id"], run_data["settings"], run_data["results"])
                    self.runs[run.run_id] = run
                    self.last_run_id = max(self.last_run_id, run.run_id)
        except FileNotFoundError:
            pass


def format_run(run):
    """Return a one-line, human-readable description of a run."""
    return f"Run {run.run_id}: settings={run.settings}, results={run.results}"


def parse_value(text):
    """Turn typed text into a number/bool when possible, otherwise keep it as text."""
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


def parse_settings(text):
    """Turn 'learning_rate=0.01, epochs=10' into {'learning_rate': 0.01, 'epochs': 10}."""
    settings = {}
    for pair in text.split(","):
        if not pair.strip():
            continue
        if "=" not in pair:
            raise ValueError(f"'{pair.strip()}' is not in name=value form")
        name, value = pair.split("=", 1)
        settings[name.strip()] = parse_value(value.strip())
    if not settings:
        raise ValueError("Please enter at least one setting")
    return settings


MENU = """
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
"""


def main():
    """Run the interactive command-line menu."""
    tracker = Tracker()
    while True:
        print(MENU)
        choice = input("Choose an option (1-9): ").strip()
        try:
            if choice == "1":
                settings = parse_settings(input("Settings (e.g. learning_rate=0.01, epochs=10): "))
                results = float(input("Result (e.g. 87.5): "))
                run = tracker.add_run(settings, results)
                print(f"Saved as {format_run(run)}")
            elif choice == "2":
                runs = tracker.list_runs()
                if not runs:
                    print("No runs recorded yet.")
                for run in runs:
                    print(format_run(run))
            elif choice == "3":
                run = tracker.get_run(int(input("Run ID: ")))
                print(format_run(run) if run else "No run with that ID.")
            elif choice == "4":
                best = tracker.get_best_run()
                print(format_run(best) if best else "No runs recorded yet.")
            elif choice == "5":
                leaderboard = tracker.get_leaderboard()
                if not leaderboard:
                    print("No runs recorded yet.")
                for rank, run in enumerate(leaderboard, start=1):
                    print(f"Rank {rank}: {format_run(run)}")
            elif choice == "6":
                name = input("Setting name (e.g. epochs): ").strip()
                value = parse_value(input("Value to match: ").strip())
                matches = tracker.filter_runs(name, value)
                if not matches:
                    print("No runs match.")
                for run in matches:
                    print(format_run(run))
            elif choice == "7":
                run_id = int(input("Run ID to delete: "))
                print("Deleted." if tracker.delete_run(run_id) else "No run with that ID.")
            elif choice == "8":
                print(f"Exported to {tracker.export_to_csv()}")
            elif choice == "9":
                print("Goodbye.")
                break
            else:
                print("Please enter a number from 1 to 9.")
        except ValueError as error:
            print(f"Invalid input: {error}")


if __name__ == "__main__":
    main()
