"""Synthetic data generation and margin experiments for Perceptron."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

try:
    from hw1.perceptron import perceptron
except ImportError:
    from perceptron import perceptron


def make_unit_vector(d, rng):
    """Return a random unit vector in R^d."""
    if d <= 0:
        raise ValueError("d must be positive.")

    v = rng.normal(size=d)
    norm = np.linalg.norm(v)
    while norm == 0:
        v = rng.normal(size=d)
        norm = np.linalg.norm(v)
    return v / norm


def sample_point_in_ball(d, R, rng):
    """Return a random point inside the radius-R Euclidean ball in R^d."""
    direction = make_unit_vector(d, rng)
    radius = R * (rng.random() ** (1.0 / d))
    return radius * direction


def generate_separable_data(n, d, gamma, R=1.0, seed=0, max_tries=100000):
    """Generate n labeled points with norm at most R and margin at least gamma."""
    if n <= 0:
        raise ValueError("n must be positive.")
    if d <= 0:
        raise ValueError("d must be positive.")
    if R <= 0:
        raise ValueError("R must be positive.")
    if gamma < 0:
        raise ValueError("gamma must be nonnegative.")
    if gamma >= R:
        raise ValueError(
            "This rejection sampler requires gamma < R; otherwise the margin "
            "constraint is impossible or degenerate."
        )
    if max_tries <= 0:
        raise ValueError("max_tries must be positive.")

    rng = np.random.default_rng(seed)
    u = make_unit_vector(d, rng)

    X = np.zeros((n, d), dtype=float)
    y = np.zeros(n, dtype=int)

    num_found = 0
    tries = 0

    while num_found < n:
        if tries >= max_tries:
            raise ValueError(
                "Could not generate enough points satisfying the norm and margin "
                "constraints. Try a smaller gamma, a larger R, or a larger "
                "max_tries."
            )

        x = sample_point_in_ball(d, R, rng)
        tries += 1

        score = float(np.dot(u, x))
        if abs(score) < gamma:
            continue

        X[num_found] = x
        y[num_found] = 1 if score >= 0 else -1
        num_found += 1

    return X, y, u


def empirical_margin(X, y, u):
    """Return min_i y_i <u, x_i> for the given dataset and separator."""
    X = np.asarray(X, dtype=float)
    y = np.asarray(y)
    u = np.asarray(u, dtype=float)

    if X.ndim != 2:
        raise ValueError("X must have shape (n, d).")
    if y.ndim != 1:
        raise ValueError("y must have shape (n,).")
    if u.ndim != 1:
        raise ValueError("u must have shape (d,).")
    if X.shape[0] != y.shape[0]:
        raise ValueError("X and y must contain the same number of examples.")
    if X.shape[1] != u.shape[0]:
        raise ValueError("u must have the same dimension as the rows of X.")

    signed_scores = y * (X @ u)
    return float(np.min(signed_scores))


def print_sanity_check(X, y, u):
    """Print a few basic checks for a generated dataset."""
    norms = np.linalg.norm(X, axis=1)
    margin = empirical_margin(X, y, u)
    num_pos = int(np.sum(y == 1))
    num_neg = int(np.sum(y == -1))

    print(f"max norm of X: {np.max(norms):.6f}")
    print(f"empirical margin: {margin:.6f}")
    print(f"class balance: +1={num_pos}, -1={num_neg}")


def _print_check_result(name, passed):
    """Print a simple pass/fail line for a verification check."""
    status = "PASSED" if passed else "FAILED"
    print(f"[{status}] {name}")


def check_generated_data_constraints(
    n=40,
    d=5,
    gamma=0.2,
    R=1.0,
    seed=0,
    tolerance=1e-10,
):
    """Verify the generated data obeys the norm and margin constraints."""
    X, y, u = generate_separable_data(n=n, d=d, gamma=gamma, R=R, seed=seed)
    max_norm = float(np.max(np.linalg.norm(X, axis=1)))
    margin = empirical_margin(X, y, u)

    norm_ok = max_norm <= R + tolerance
    margin_ok = margin >= gamma - tolerance
    return norm_ok and margin_ok


def run_data_generation_checks():
    """Run lightweight checks for the synthetic data generator."""
    passed = check_generated_data_constraints()
    _print_check_result(
        "Generated data satisfies norm and margin constraints",
        passed,
    )
    if passed:
        print("Data generation checks passed.")
    else:
        print("Data generation checks failed.")
    return passed


def run_margin_experiment(
    gamma_values,
    n=100,
    d=5,
    R=1.0,
    trials=10,
    base_seed=0,
    max_tries=100000,
):
    """Run one-pass Perceptron experiments across multiple margin values."""
    if trials <= 0:
        raise ValueError("trials must be positive.")

    records = []

    for gamma_index, gamma in enumerate(gamma_values):
        inv_gamma_sq = 1.0 / (gamma ** 2)
        bound = (R ** 2) / (gamma ** 2)

        for trial in range(trials):
            seed = base_seed + gamma_index * trials + trial
            X, y, u = generate_separable_data(
                n=n,
                d=d,
                gamma=gamma,
                R=R,
                seed=seed,
                max_tries=max_tries,
            )
            _, mistakes, _ = perceptron(X, y, max_passes=1)

            records.append(
                {
                    "gamma": float(gamma),
                    "trial": trial,
                    "seed": seed,
                    "inv_gamma_sq": inv_gamma_sq,
                    "mistakes": int(mistakes),
                    "theoretical_bound": bound,
                    "empirical_margin": empirical_margin(X, y, u),
                }
            )

    return records


def plot_margin_experiment(records, save_path=None, overlay_bound=True):
    """Plot average mistakes against 1 / gamma^2 and save the figure."""
    if not records:
        raise ValueError("records must be nonempty.")

    if save_path is None:
        save_path = Path("hw1/plots/mistakes_vs_inv_gamma_sq.png")
    else:
        save_path = Path(save_path)

    grouped = {}
    for record in records:
        gamma = record["gamma"]
        if gamma not in grouped:
            grouped[gamma] = {
                "inv_gamma_sq": record["inv_gamma_sq"],
                "mistakes": [],
                "theoretical_bound": record["theoretical_bound"],
            }
        grouped[gamma]["mistakes"].append(record["mistakes"])

    gammas = sorted(grouped)
    x_values = np.array([grouped[gamma]["inv_gamma_sq"] for gamma in gammas], dtype=float)
    avg_mistakes = np.array(
        [np.mean(grouped[gamma]["mistakes"]) for gamma in gammas],
        dtype=float,
    )
    bounds = np.array(
        [grouped[gamma]["theoretical_bound"] for gamma in gammas],
        dtype=float,
    )

    save_path.parent.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(7, 5))
    plt.plot(x_values, avg_mistakes, marker="o", linewidth=2, label="Average mistakes")
    if overlay_bound:
        plt.plot(
            x_values,
            bounds,
            marker="s",
            linestyle="--",
            linewidth=1.5,
            label=r"Theoretical bound $R^2 / \gamma^2$",
        )
    plt.xlabel(r"$1 / \gamma^2$")
    plt.ylabel("Average Perceptron mistakes")
    plt.title("Perceptron Mistakes vs. Inverse Margin Squared")
    plt.legend()
    plt.tight_layout()
    plt.savefig(save_path, dpi=200)
    plt.close()

    return save_path


def print_margin_experiment_summary(records):
    """Print a short summary of average mistakes for each margin value."""
    if not records:
        raise ValueError("records must be nonempty.")

    grouped = {}
    for record in records:
        gamma = record["gamma"]
        if gamma not in grouped:
            grouped[gamma] = {
                "inv_gamma_sq": record["inv_gamma_sq"],
                "mistakes": [],
                "theoretical_bound": record["theoretical_bound"],
            }
        grouped[gamma]["mistakes"].append(record["mistakes"])

    print("\nMargin experiment summary:")
    for gamma in sorted(grouped, reverse=True):
        inv_gamma_sq = grouped[gamma]["inv_gamma_sq"]
        avg_mistakes = float(np.mean(grouped[gamma]["mistakes"]))
        bound = grouped[gamma]["theoretical_bound"]
        print(
            f"gamma={gamma:.3f}, 1/gamma^2={inv_gamma_sq:.3f}, "
            f"avg mistakes={avg_mistakes:.3f}, bound={bound:.3f}"
        )


def run_dimension_experiment(
    dimensions,
    n=100,
    gamma=0.25,
    R=1.0,
    trials=10,
    base_seed=0,
    max_tries=100000,
):
    """Run one-pass Perceptron experiments across multiple dimensions."""
    if trials <= 0:
        raise ValueError("trials must be positive.")

    records = []

    for dim_index, d in enumerate(dimensions):
        if d <= 0:
            raise ValueError("All dimensions must be positive.")

        for trial in range(trials):
            seed = base_seed + dim_index * trials + trial
            X, y, u = generate_separable_data(
                n=n,
                d=d,
                gamma=gamma,
                R=R,
                seed=seed,
                max_tries=max_tries,
            )
            _, mistakes, _ = perceptron(X, y, max_passes=1)

            records.append(
                {
                    "dimension": int(d),
                    "trial": trial,
                    "seed": seed,
                    "gamma": float(gamma),
                    "R": float(R),
                    "mistakes": int(mistakes),
                    "empirical_margin": empirical_margin(X, y, u),
                }
            )

    return records


def plot_dimension_experiment(records, save_path=None):
    """Plot average mistakes versus dimension and save the figure."""
    if not records:
        raise ValueError("records must be nonempty.")

    if save_path is None:
        save_path = Path("hw1/plots/mistakes_vs_dimension.png")
    else:
        save_path = Path(save_path)

    grouped = {}
    for record in records:
        d = record["dimension"]
        if d not in grouped:
            grouped[d] = []
        grouped[d].append(record["mistakes"])

    dimensions = np.array(sorted(grouped), dtype=int)
    avg_mistakes = np.array(
        [np.mean(grouped[d]) for d in dimensions],
        dtype=float,
    )

    save_path.parent.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(7, 5))
    plt.plot(dimensions, avg_mistakes, marker="o", linewidth=2)
    plt.xlabel("Dimension d")
    plt.ylabel("Average Perceptron mistakes")
    plt.title("Perceptron Mistakes vs. Dimension")
    plt.tight_layout()
    plt.savefig(save_path, dpi=200)
    plt.close()

    return save_path


def print_dimension_experiment_summary(records):
    """Print a short summary of average mistakes for each dimension."""
    if not records:
        raise ValueError("records must be nonempty.")

    grouped = {}
    for record in records:
        d = record["dimension"]
        if d not in grouped:
            grouped[d] = []
        grouped[d].append(record["mistakes"])

    gamma = records[0]["gamma"]
    R = records[0]["R"]

    print(f"\nDimension experiment summary (gamma={gamma:.3f}, R={R:.3f}):")
    for d in sorted(grouped):
        avg_mistakes = float(np.mean(grouped[d]))
        print(f"d={d:3d}, avg mistakes={avg_mistakes:.3f}")


def run_small_margin_experiment(
    gamma_values,
    n=100,
    d=5,
    R=1.0,
    trials=10,
    base_seed=0,
    max_tries=100000,
):
    """Run one-pass Perceptron experiments for progressively smaller margins."""
    if trials <= 0:
        raise ValueError("trials must be positive.")

    records = []

    for gamma_index, gamma in enumerate(gamma_values):
        for trial in range(trials):
            seed = base_seed + gamma_index * trials + trial
            X, y, u = generate_separable_data(
                n=n,
                d=d,
                gamma=gamma,
                R=R,
                seed=seed,
                max_tries=max_tries,
            )
            _, mistakes, _ = perceptron(X, y, max_passes=1)

            records.append(
                {
                    "gamma": float(gamma),
                    "trial": trial,
                    "seed": seed,
                    "mistakes": int(mistakes),
                    "empirical_margin": empirical_margin(X, y, u),
                }
            )

    return records


def plot_small_margin_experiment(records, save_path=None):
    """Plot average Perceptron mistakes versus gamma and save the figure."""
    if not records:
        raise ValueError("records must be nonempty.")

    if save_path is None:
        save_path = Path("hw1/plots/mistakes_vs_gamma_small.png")
    else:
        save_path = Path(save_path)

    grouped = {}
    for record in records:
        gamma = record["gamma"]
        if gamma not in grouped:
            grouped[gamma] = []
        grouped[gamma].append(record["mistakes"])

    gammas = np.array(sorted(grouped), dtype=float)
    avg_mistakes = np.array(
        [np.mean(grouped[gamma]) for gamma in gammas],
        dtype=float,
    )

    save_path.parent.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(7, 5))
    plt.plot(gammas, avg_mistakes, marker="o", linewidth=2)
    plt.xlabel("Margin gamma")
    plt.ylabel("Average Perceptron mistakes")
    plt.title("Perceptron Mistakes as Gamma Approaches Zero")
    plt.tight_layout()
    plt.savefig(save_path, dpi=200)
    plt.close()

    return save_path


def print_small_margin_experiment_summary(records):
    """Print a short summary of how mistakes change as gamma decreases."""
    if not records:
        raise ValueError("records must be nonempty.")

    grouped = {}
    for record in records:
        gamma = record["gamma"]
        if gamma not in grouped:
            grouped[gamma] = []
        grouped[gamma].append(record["mistakes"])

    print("\nSmall-margin experiment summary:")
    for gamma in sorted(grouped, reverse=True):
        avg_mistakes = float(np.mean(grouped[gamma]))
        print(f"gamma={gamma:.4f}, avg mistakes={avg_mistakes:.3f}")

    largest_gamma = max(grouped)
    smallest_gamma = min(grouped)
    largest_avg = float(np.mean(grouped[largest_gamma]))
    smallest_avg = float(np.mean(grouped[smallest_gamma]))

    if smallest_avg > largest_avg:
        print("Trend: average mistakes increase as gamma gets smaller.")
    elif smallest_avg < largest_avg:
        print("Trend: average mistakes decrease as gamma gets smaller.")
    else:
        print("Trend: average mistakes stayed roughly flat across these gamma values.")


def main():
    """Run the three Perceptron experiments and save their plots."""
    margin_records = run_margin_experiment(
        gamma_values=[0.7, 0.5, 0.35, 0.25, 0.2],
        n=50,
        d=5,
        R=1.0,
        trials=8,
        base_seed=123,
    )
    margin_plot_path = plot_margin_experiment(margin_records)
    print_margin_experiment_summary(margin_records)
    print(f"Saved plot to: {margin_plot_path}")

    dimension_records = run_dimension_experiment(
        dimensions=[2, 5, 10, 20, 40],
        n=50,
        gamma=0.25,
        R=1.0,
        trials=8,
        base_seed=456,
    )
    dimension_plot_path = plot_dimension_experiment(dimension_records)
    print_dimension_experiment_summary(dimension_records)
    print(f"Saved plot to: {dimension_plot_path}")

    small_margin_records = run_small_margin_experiment(
        gamma_values=[0.4, 0.25, 0.15, 0.1, 0.07, 0.05],
        n=50,
        d=5,
        R=1.0,
        trials=8,
        base_seed=789,
    )
    small_margin_plot_path = plot_small_margin_experiment(small_margin_records)
    print_small_margin_experiment_summary(small_margin_records)
    print(f"Saved plot to: {small_margin_plot_path}")


if __name__ == "__main__":
    main()
