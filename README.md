# Iterative vs. Recursive Maximum Search on Exam Scores

Course project for **Analisis Kompleksitas Algoritma (CII2C2)**, Telkom University.
It compares the efficiency of an iterative and a recursive algorithm that find the
highest exam score in an array of integers. The comparison is done both in theory
(Big-O) and in practice (running time measured at different input sizes).

## Algorithms

| | Iterative | Recursive (linear, n-1) |
|---|---|---|
| Idea | Loop over the array and keep the largest value seen so far | `max(A[0..n-1]) = larger of A[n-1] and max(A[0..n-2])`, base case `n = 1` |
| Comparisons | `n - 1` | `T(n) = T(n-1) + 1, T(1) = 0  ->  n - 1` |
| Time | `Θ(n)` | `Θ(n)` |
| Extra space | `O(1)` | `O(n)` (call stack depth `n`) |

Best, average and worst case are all `Θ(n)`, because every element has to be checked.
The data scenarios change only how often the running maximum is updated:

- **best**: descending scores, the maximum is first, so it is never updated
- **random**: average case
- **worst**: ascending scores, the maximum is updated at every step

## Sample result

Random scores, median of 10 runs:

![Running time: iterative vs recursive](docs/sample_running_time.png)

## Features (terminal app)

1. Main menu
2. Choose the algorithm: iterative, recursive, or both
3. Choose the input size(s): presets (1-1,000 / 100-100,000) or custom
4. Comparison table of running times, also saved to `results/*.csv`
5. Running-time graph (linear and log-log), also saved to `results/*.png`

Plus: find the maximum of scores you type yourself, and a Big-O summary screen.

## How to run

```bash
pip install -r requirements.txt
python main.py
```

## Project structure

```
max_search.py   the two algorithms
benchmark.py    data generation (scenarios) and running-time measurement
report.py       comparison table, CSV export, graph
main.py         terminal menu
```

## Notes on the measurements

- Each size is timed several times (default 10) and the **median** is reported,
  using `time.perf_counter_ns`.
- Python's default recursion limit is about 1,000. For deeper recursion the app raises the limit
  and runs the measurement in a thread with a 256 MB stack. The recursive algorithm
  needing this is itself evidence of its `O(n)` space cost. The app caps recursive
  input at n = 500,000.
- The recursive function passes an index instead of slicing the list. Slicing
  (`scores[1:]`) copies the list on every call, which would make it `O(n^2)`.
