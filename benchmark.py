"""
Running-time measurement for the two maximum-search algorithms.

- Data      : exam scores, integers 0-100
- Scenarios : random, best case (descending: max is first, the running
              maximum is never updated) and worst case (ascending: the
              running maximum is updated at every step)
- Timing    : time.perf_counter_ns, repeated R times, median reported

Linear recursion needs a call depth of n, so every measurement runs inside
a worker thread with a large stack and a raised recursion limit.
"""

import random
import statistics
import sys
import threading
import time

from max_search import max_iterative, max_recursive

ALGORITHMS = {
    "iterative": max_iterative,
    "recursive": max_recursive,
}

SCENARIOS = {
    "random": "Random scores (average case)",
    "best": "Descending scores, max at the front (best case)",
    "worst": "Ascending scores, max at the end (worst case)",
}

STACK_SIZE = 256 * 1024 * 1024      # 256 MB, enough for n in the hundreds of thousands


def generate_scores(n, scenario="random", seed=42):
    rng = random.Random(seed)
    scores = [rng.randint(0, 100) for _ in range(n)]
    if scenario == "best":
        scores.sort(reverse=True)
    elif scenario == "worst":
        scores.sort()
    return scores


def _measure(func, data, repeats):
    """Median running time in milliseconds, plus the returned maximum."""
    times = []
    result = None
    for _ in range(repeats):
        start = time.perf_counter_ns()
        result = func(data)
        times.append(time.perf_counter_ns() - start)
    return statistics.median(times) / 1_000_000, result


def _run_in_big_stack(target):
    """Run target() in a thread with a large stack; re-raise any error."""
    box = {}

    def wrapper():
        try:
            box["value"] = target()
        except BaseException as exc:            # noqa: BLE001
            box["error"] = exc

    old_size = threading.stack_size()
    threading.stack_size(STACK_SIZE)
    try:
        worker = threading.Thread(target=wrapper)
        worker.start()
        worker.join()
    finally:
        threading.stack_size(old_size)
    if "error" in box:
        raise box["error"]
    return box["value"]


def time_on_data(scores, algorithms=("iterative", "recursive"), repeats=1):
    """Time the chosen algorithms on user-supplied scores.
    Returns {name: (ms, max_value)}."""
    sys.setrecursionlimit(max(len(scores) + 1_000, sys.getrecursionlimit()))
    return _run_in_big_stack(
        lambda: {name: _measure(ALGORITHMS[name], scores, repeats) for name in algorithms}
    )


def run_benchmark(sizes, algorithms=("iterative", "recursive"),
                  scenario="random", repeats=10, progress=None):
    """
    Returns a list of rows:
        {"n", "scenario", "iterative_ms", "recursive_ms", "max_value"}
    Keys for algorithms that were not selected are left out.
    """
    sys.setrecursionlimit(max(max(sizes) + 1_000, sys.getrecursionlimit()))
    rows = []

    def work():
        for n in sizes:
            data = generate_scores(n, scenario)
            row = {"n": n, "scenario": scenario}
            for name in algorithms:
                ms, value = _measure(ALGORITHMS[name], data, repeats)
                if value != max(data):
                    raise AssertionError(f"{name} returned a wrong maximum")
                row[f"{name}_ms"] = ms
                row["max_value"] = value
            rows.append(row)
            if progress:
                progress(row)
        return rows

    return _run_in_big_stack(work)
