"""Comparison table (terminal + CSV) and running-time graph."""

import csv


def format_table(rows):
    has_it = "iterative_ms" in rows[0]
    has_rec = "recursive_ms" in rows[0]

    headers = ["n"]
    if has_it:
        headers.append("Iterative (ms)")
    if has_rec:
        headers.append("Recursive (ms)")
    if has_it and has_rec:
        headers.append("Rec / Iter")
    headers.append("Max score")

    body = []
    for r in rows:
        line = [f"{r['n']:,}"]
        if has_it:
            line.append(f"{r['iterative_ms']:.4f}")
        if has_rec:
            line.append(f"{r['recursive_ms']:.4f}")
        if has_it and has_rec:
            ratio = r["recursive_ms"] / r["iterative_ms"] if r["iterative_ms"] else float("nan")
            line.append(f"{ratio:.2f}x")
        line.append(str(r["max_value"]))
        body.append(line)

    widths = [max(len(h), *(len(b[i]) for b in body)) for i, h in enumerate(headers)]
    sep = "+" + "+".join("-" * (w + 2) for w in widths) + "+"

    def fmt(cells):
        return "| " + " | ".join(c.rjust(w) for c, w in zip(cells, widths)) + " |"

    lines = [sep, fmt(headers), sep] + [fmt(b) for b in body] + [sep]
    return "\n".join(lines)


def save_csv(rows, path):
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def plot(rows, path, show=True):
    """Two panels: linear axes (shape of growth) and log-log axes (small n)."""
    import matplotlib
    if not show:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    n = [r["n"] for r in rows]
    scenario = rows[0]["scenario"]
    series = []
    if "iterative_ms" in rows[0]:
        series.append(("Iterative", [r["iterative_ms"] for r in rows], "o"))
    if "recursive_ms" in rows[0]:
        series.append(("Recursive (n-1)", [r["recursive_ms"] for r in rows], "s"))

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    for ax, log in zip(axes, (False, True)):
        for label, ys, marker in series:
            ax.plot(n, ys, marker=marker, label=label)
        ax.set_xlabel("Input size n" + (" (log scale)" if log else ""))
        ax.set_ylabel("Median running time (ms)" + (" (log scale)" if log else ""))
        if log:
            ax.set_xscale("log")
            ax.set_yscale("log")
        ax.grid(True, which="both", alpha=0.3)
        ax.legend()
    axes[0].set_title("Linear scale")
    axes[1].set_title("Log-log scale")
    fig.suptitle(f"Maximum search running time - scenario: {scenario}")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    if show:
        plt.show()
    plt.close(fig)
