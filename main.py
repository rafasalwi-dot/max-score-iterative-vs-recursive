"""
Terminal application: iterative vs. recursive maximum search
on an array of exam scores.

Features
  1. Main menu
  2. Choose the algorithm: iterative, recursive, or both
  3. Choose the input size(s)
  4. Comparison table of running times (also saved as CSV)
  5. Running-time graph (shown and saved as PNG)
"""

import os
import random

from benchmark import SCENARIOS, run_benchmark, time_on_data
from report import format_table, plot, save_csv

OUTPUT_DIR = "results"

PRESET_SIZES = {
    "1": ("Small  (1 - 1,000)", [1, 10, 20, 50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 1000]),
    "2": ("Large  (100 - 100,000)", [100, 1_000, 10_000, 25_000, 50_000, 75_000, 100_000]),
    "3": ("Full   (1 - 100,000)", [1, 10, 100, 500, 1_000, 5_000, 10_000, 50_000, 100_000]),
}

MAX_RECURSIVE_N = 500_000

last_results = {}       # scenario -> rows


# ---------------------------------------------------------------- input helpers

def ask_choice(prompt, valid):
    while True:
        value = input(prompt).strip().lower()
        if value in valid:
            return value
        print(f"  Invalid choice. Options: {', '.join(valid)}")


def ask_int(prompt, minimum=1, maximum=None, default=None):
    while True:
        raw = input(prompt).strip().replace(",", "").replace(".", "").replace("_", "")
        if not raw and default is not None:
            return default
        if raw.isdigit():
            value = int(raw)
            if value >= minimum and (maximum is None or value <= maximum):
                return value
        limit = f" and <= {maximum:,}" if maximum else ""
        print(f"  Enter a whole number >= {minimum}{limit}.")


def ask_algorithms():
    print("\nAlgorithm:")
    print("  1. Iterative")
    print("  2. Recursive")
    print("  3. Both (comparison)")
    choice = ask_choice("Choose [1-3]: ", ["1", "2", "3"])
    return {"1": ("iterative",), "2": ("recursive",), "3": ("iterative", "recursive")}[choice]


def ask_sizes(algorithms):
    print("\nInput sizes:")
    for key, (label, sizes) in PRESET_SIZES.items():
        print(f"  {key}. {label}: {', '.join(f'{s:,}' for s in sizes)}")
    print("  4. Custom (type your own sizes)")
    choice = ask_choice("Choose [1-4]: ", ["1", "2", "3", "4"])
    if choice != "4":
        return PRESET_SIZES[choice][1]

    limit = MAX_RECURSIVE_N if "recursive" in algorithms else None
    while True:
        raw = input("Sizes separated by spaces (e.g. 10 100 1000 50000): ")
        try:
            sizes = sorted({int(x.replace(",", "").replace("_", "")) for x in raw.split()})
        except ValueError:
            print("  Use whole numbers only.")
            continue
        if not sizes or sizes[0] < 1:
            print("  Every size must be >= 1.")
            continue
        if limit and sizes[-1] > limit:
            print(f"  Recursive depth is capped at n = {limit:,} in this app.")
            continue
        return sizes


def ask_scenarios():
    print("\nData scenario:")
    keys = list(SCENARIOS)
    for i, key in enumerate(keys, 1):
        print(f"  {i}. {SCENARIOS[key]}")
    print(f"  {len(keys) + 1}. All scenarios")
    choice = ask_choice(f"Choose [1-{len(keys) + 1}]: ", [str(i) for i in range(1, len(keys) + 2)])
    idx = int(choice)
    return keys if idx == len(keys) + 1 else [keys[idx - 1]]


# ---------------------------------------------------------------- menu actions

def find_max_once():
    print("\n--- Find the highest exam score ---")
    print("  1. Type the scores manually")
    print("  2. Generate n random scores (0-100)")
    source = ask_choice("Choose [1-2]: ", ["1", "2"])
    if source == "1":
        while True:
            raw = input("Scores separated by spaces: ")
            try:
                scores = [int(x) for x in raw.split()]
                if scores:
                    break
            except ValueError:
                pass
            print("  Enter at least one whole number.")
    else:
        n = ask_int("Number of scores n: ", 1, MAX_RECURSIVE_N)
        scores = [random.randint(0, 100) for _ in range(n)]
        preview = ", ".join(map(str, scores[:15])) + (" ..." if n > 15 else "")
        print(f"  Scores: [{preview}]")

    algorithms = ask_algorithms()
    results = time_on_data(scores, algorithms, repeats=5)
    print()
    for name, (ms, value) in results.items():
        print(f"  {name.capitalize():<10}: max score = {value}   ({ms:.4f} ms)")


def run_comparison():
    print("\n--- Running-time comparison ---")
    algorithms = ask_algorithms()
    sizes = ask_sizes(algorithms)
    scenarios = ask_scenarios()
    repeats = ask_int("Repetitions per size (median is used) [default 10]: ", 1, 1000, default=10)

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    for scenario in scenarios:
        print(f"\nScenario: {SCENARIOS[scenario]}")
        print("Running", end="", flush=True)
        rows = run_benchmark(sizes, algorithms, scenario, repeats,
                             progress=lambda _row: print(".", end="", flush=True))
        print(" done\n")
        print(format_table(rows))
        csv_path = os.path.join(OUTPUT_DIR, f"running_time_{scenario}.csv")
        save_csv(rows, csv_path)
        print(f"Table saved to {csv_path}")
        last_results[scenario] = rows

    if ask_choice("\nShow the graph now? [y/n]: ", ["y", "n"]) == "y":
        show_graph()
    else:
        for scenario in scenarios:
            path = os.path.join(OUTPUT_DIR, f"running_time_{scenario}.png")
            plot(last_results[scenario], path, show=False)
            print(f"Graph saved to {path}")


def show_graph():
    if not last_results:
        print("\nNo results yet. Run a comparison first (menu 2).")
        return
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    for scenario, rows in last_results.items():
        path = os.path.join(OUTPUT_DIR, f"running_time_{scenario}.png")
        try:
            plot(rows, path, show=True)
        except Exception:                       # no display available
            plot(rows, path, show=False)
        print(f"Graph saved to {path}")


def show_theory():
    print("""
--- Complexity summary ---
                     Iterative                 Recursive (n-1)
Comparisons          n - 1                     T(n) = T(n-1) + 1, T(1) = 0
                                               -> T(n) = n - 1
Time complexity      O(n)  [Theta(n)]          O(n)  [Theta(n)]
Extra space          O(1)  (one variable)      O(n)  (n stack frames)
Best / worst case    Theta(n) both: every element must be checked once.
                     Only the number of max-updates changes
                     (0 for descending data, n-1 for ascending data).

Both are linear, but the recursive version pays for a function call per
element (frame creation, argument passing, return), so its constant factor
is larger and its memory use grows with n.
""")


# ---------------------------------------------------------------- main loop

def main():
    menu = {
        "1": ("Find the highest exam score", find_max_once),
        "2": ("Run running-time comparison (table + graph)", run_comparison),
        "3": ("Show graph of the last comparison", show_graph),
        "4": ("Complexity summary (Big-O)", show_theory),
    }
    while True:
        print("\n" + "=" * 60)
        print("  MAXIMUM EXAM SCORE: ITERATIVE vs RECURSIVE")
        print("=" * 60)
        for key, (label, _) in menu.items():
            print(f"  {key}. {label}")
        print("  0. Exit")
        choice = ask_choice("Choose [0-4]: ", ["0", *menu])
        if choice == "0":
            print("Bye!")
            break
        menu[choice][1]()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nBye!")
