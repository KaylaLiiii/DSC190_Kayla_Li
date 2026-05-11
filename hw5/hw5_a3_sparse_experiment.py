"""HW5 Part A3: sparse 0-1 search vs. convex surrogate optimization.

This script compares two learning procedures on synthetic sparse linear
classification data.

1. Approximate proper sparse 0-1 search:
   Enumerates supports of size at most k and weights from a finite grid.
   This is proper because the returned classifier is k-sparse, but it is
   approximate because it only searches the chosen grid values.

2. Convex surrogate method:
   Fits an l1-penalized logistic regression model with no intercept. This
   optimizes a convex surrogate objective and may encourage sparsity, but it
   is not proper k-sparse 0-1 ERM and does not guarantee exactly k nonzeros.

Run:
    python hw5_a3_sparse_experiment.py
"""

import itertools
import math
import time

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

try:
    from sklearn.linear_model import LogisticRegression

    SKLEARN_AVAILABLE = True
except ImportError:
    LogisticRegression = None
    SKLEARN_AVAILABLE = False


SEED = 190291
WEIGHT_GRID = np.array([-2.0, -1.0, -0.5, 0.5, 1.0, 2.0])
NOISE_RATE = 0.10
TRUE_S = 2
N_TRAIN = 80
N_VAL = 200
L1_C = 0.6
FALLBACK_L1_ALPHA = 0.04


def sign_pm_one(scores):
    """Return +1 for nonnegative scores and -1 otherwise."""
    return np.where(scores >= 0.0, 1, -1)


def agreement(y_true, y_pred):
    """Compute the fraction of labels that agree."""
    return float(np.mean(y_true == y_pred))


def logistic_loss_pm_one(X, y, w):
    """Mean logistic loss log(1 + exp(-y <w, x>)) for y in {-1, +1}."""
    margins = y * (X @ w)
    return float(np.mean(np.logaddexp(0.0, -margins)))


def generate_sparse_linear_data(d, n_train, n_val, true_s, noise_rate, rng):
    """Generate Gaussian binary classification data from a sparse separator."""
    if true_s > d:
        raise ValueError("true_s must be at most d")

    support = rng.choice(d, size=true_s, replace=False)
    w_star = np.zeros(d)
    w_star[support] = rng.choice([-2.0, -1.0, 1.0, 2.0], size=true_s)

    n_total = n_train + n_val
    X = rng.normal(loc=0.0, scale=1.0, size=(n_total, d))
    y = sign_pm_one(X @ w_star)

    flips = rng.random(n_total) < noise_rate
    y[flips] *= -1

    X_train = X[:n_train]
    y_train = y[:n_train]
    X_val = X[n_train:]
    y_val = y[n_train:]

    return X_train, y_train, X_val, y_val, w_star


def count_sparse_grid_candidates(d, k, grid_size):
    """Count all candidates searched by the sparse grid procedure."""
    total = 1
    for support_size in range(1, k + 1):
        total += math.comb(d, support_size) * (grid_size ** support_size)
    return total


def sparse_grid_search_01(X_train, y_train, X_val, y_val, k, weight_grid):
    """Approximate proper sparse 0-1 search over supports and grid weights.

    The search is proper because every returned classifier has support size at
    most k. It is approximate because each nonzero coefficient must lie in the
    finite grid supplied by weight_grid, so it is not exact empirical 0-1 ERM
    over all real-valued k-sparse linear classifiers.
    """
    start = time.perf_counter()

    n_train, d = X_train.shape
    best_train_acc = -np.inf
    best_w = np.zeros(d)
    candidates = 0

    # Include the size-zero support: the all-zero classifier predicts +1.
    zero_pred = sign_pm_one(np.zeros(n_train))
    best_train_acc = agreement(y_train, zero_pred)
    candidates += 1

    for support_size in range(1, k + 1):
        grid_weights = np.array(
            list(itertools.product(weight_grid, repeat=support_size)), dtype=float
        )

        for support in itertools.combinations(range(d), support_size):
            support = np.array(support)
            scores = X_train[:, support] @ grid_weights.T
            preds = sign_pm_one(scores)
            accs = np.mean(preds == y_train[:, None], axis=0)

            local_best_index = int(np.argmax(accs))
            local_best_acc = float(accs[local_best_index])

            if local_best_acc > best_train_acc:
                best_train_acc = local_best_acc
                best_w = np.zeros(d)
                best_w[support] = grid_weights[local_best_index]

            candidates += grid_weights.shape[0]

    runtime = time.perf_counter() - start
    val_pred = sign_pm_one(X_val @ best_w)

    return {
        "weight": best_w,
        "train_acc": best_train_acc,
        "val_acc": agreement(y_val, val_pred),
        "runtime": runtime,
        "candidates": candidates,
    }


def soft_threshold(values, threshold):
    """Apply the coordinatewise proximal operator for the l1 norm."""
    return np.sign(values) * np.maximum(np.abs(values) - threshold, 0.0)


def fallback_l1_logistic_regression(X_train, y_train, alpha, max_iter=2500, tol=1e-7):
    """Simple proximal-gradient l1 logistic regression fallback.

    This is used only if sklearn is unavailable. It minimizes the empirical
    logistic loss plus alpha * ||w||_1 with no intercept.
    """
    n_train, d = X_train.shape
    w = np.zeros(d)

    spectral_norm = np.linalg.norm(X_train, ord=2)
    smoothness = (spectral_norm ** 2) / (4.0 * n_train)
    step_size = 1.0 / (smoothness + 1e-12)

    previous_objective = np.inf
    for _ in range(max_iter):
        margins = y_train * (X_train @ w)
        factors = -y_train / (1.0 + np.exp(np.clip(margins, -50.0, 50.0)))
        grad = (X_train.T @ factors) / n_train
        w = soft_threshold(w - step_size * grad, step_size * alpha)

        objective = logistic_loss_pm_one(X_train, y_train, w) + alpha * np.sum(np.abs(w))
        if abs(previous_objective - objective) < tol:
            break
        previous_objective = objective

    return w


def l1_logistic_baseline(X_train, y_train, X_val, y_val, k):
    """Fit l1-penalized logistic regression and evaluate 0-1 agreement."""
    start = time.perf_counter()

    if SKLEARN_AVAILABLE:
        y_train_01 = (y_train == 1).astype(int)
        model = LogisticRegression(
            penalty="l1",
            solver="liblinear",
            fit_intercept=False,
            C=L1_C,
            max_iter=1000,
            random_state=SEED,
        )
        model.fit(X_train, y_train_01)
        w = model.coef_.reshape(-1)
    else:
        w = fallback_l1_logistic_regression(
            X_train, y_train, alpha=FALLBACK_L1_ALPHA
        )

    runtime = time.perf_counter() - start
    train_pred = sign_pm_one(X_train @ w)
    val_pred = sign_pm_one(X_val @ w)
    nonzeros = int(np.sum(np.abs(w) > 1e-8))

    return {
        "weight": w,
        "train_acc": agreement(y_train, train_pred),
        "val_acc": agreement(y_val, val_pred),
        "runtime": runtime,
        "val_log_loss": logistic_loss_pm_one(X_val, y_val, w),
        "nonzeros": nonzeros,
        "is_k_sparse": nonzeros <= k,
    }


def run_single_trial(d, k, rng):
    """Generate one dataset and run both methods on it."""
    X_train, y_train, X_val, y_val, _ = generate_sparse_linear_data(
        d=d,
        n_train=N_TRAIN,
        n_val=N_VAL,
        true_s=min(TRUE_S, d),
        noise_rate=NOISE_RATE,
        rng=rng,
    )

    sparse_result = sparse_grid_search_01(
        X_train=X_train,
        y_train=y_train,
        X_val=X_val,
        y_val=y_val,
        k=k,
        weight_grid=WEIGHT_GRID,
    )
    l1_result = l1_logistic_baseline(
        X_train=X_train,
        y_train=y_train,
        X_val=X_val,
        y_val=y_val,
        k=k,
    )

    return {
        "d": d,
        "k": k,
        "candidates": sparse_result["candidates"],
        "sparse_time": sparse_result["runtime"],
        "sparse_train_acc": sparse_result["train_acc"],
        "sparse_val_acc": sparse_result["val_acc"],
        "l1_time": l1_result["runtime"],
        "l1_train_acc": l1_result["train_acc"],
        "l1_val_acc": l1_result["val_acc"],
        "l1_val_log_loss": l1_result["val_log_loss"],
        "l1_nonzeros": l1_result["nonzeros"],
        "l1_is_k_sparse": l1_result["is_k_sparse"],
    }


def run_scaling_experiment(settings, seed_offset):
    """Run a list of (d, k) settings and return a results DataFrame."""
    rows = []
    for index, (d, k) in enumerate(settings):
        rng = np.random.default_rng(SEED + seed_offset + index)
        rows.append(run_single_trial(d=d, k=k, rng=rng))
    return pd.DataFrame(rows)


def save_runtime_plot(df, x_col, output_path, title):
    """Save a runtime comparison plot."""
    plt.figure(figsize=(7, 4.5))
    plt.plot(df[x_col], df["sparse_time"], marker="o", label="Sparse grid 0-1")
    plt.plot(df[x_col], df["l1_time"], marker="s", label="L1 logistic")
    plt.xlabel(x_col)
    plt.ylabel("Runtime (seconds)")
    plt.title(title)
    plt.yscale("log")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.close()


def save_accuracy_plot(df, x_col, output_path, title):
    """Save a validation agreement comparison plot."""
    plt.figure(figsize=(7, 4.5))
    plt.plot(df[x_col], df["sparse_val_acc"], marker="o", label="Sparse grid 0-1")
    plt.plot(df[x_col], df["l1_val_acc"], marker="s", label="L1 logistic")
    plt.xlabel(x_col)
    plt.ylabel("Validation agreement")
    plt.ylim(0.0, 1.02)
    plt.title(title)
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.close()


def print_latex_table(df, caption):
    """Print a compact LaTeX table for the assignment write-up."""
    table_columns = [
        "d",
        "k",
        "candidates",
        "sparse_time",
        "sparse_train_acc",
        "sparse_val_acc",
        "l1_time",
        "l1_train_acc",
        "l1_val_acc",
        "l1_val_log_loss",
        "l1_nonzeros",
    ]
    rounded = df.loc[:, table_columns].copy()
    rounded["sparse_time"] = rounded["sparse_time"].map(lambda x: f"{x:.4f}")
    rounded["sparse_train_acc"] = rounded["sparse_train_acc"].map(lambda x: f"{x:.3f}")
    rounded["sparse_val_acc"] = rounded["sparse_val_acc"].map(lambda x: f"{x:.3f}")
    rounded["l1_time"] = rounded["l1_time"].map(lambda x: f"{x:.4f}")
    rounded["l1_train_acc"] = rounded["l1_train_acc"].map(lambda x: f"{x:.3f}")
    rounded["l1_val_acc"] = rounded["l1_val_acc"].map(lambda x: f"{x:.3f}")
    rounded["l1_val_log_loss"] = rounded["l1_val_log_loss"].map(lambda x: f"{x:.3f}")

    print()
    print(caption)
    print(rounded.to_latex(index=False, escape=True))


def print_interpretation():
    """Print a short interpretation paragraph for the homework write-up."""
    sklearn_note = (
        "The l1 logistic model was fit with sklearn's liblinear solver."
        if SKLEARN_AVAILABLE
        else "The l1 logistic model used a simple proximal-gradient fallback."
    )
    print()
    print("Interpretation paragraph:")
    print(
        "The sparse grid baseline directly searches over proper k-sparse linear "
        "classifiers and selects the classifier with the best empirical 0-1 "
        "agreement among the enumerated grid candidates. Because the coefficients "
        "are restricted to a finite grid, this is an approximate proper sparse "
        "0-1 search rather than exact ERM over all real-valued k-sparse vectors. "
        "Its candidate count grows combinatorially with d and k, which is reflected "
        "in the runtime plots. The l1 logistic method instead optimizes a convex "
        "surrogate objective over linear predictors with an l1 penalty. It is much "
        "less tied to enumerating supports, but its objective is logistic loss rather "
        "than empirical 0-1 agreement. The l1 penalty can encourage sparse-looking "
        "solutions, but the returned predictor is not guaranteed to have at most k "
        "nonzero coefficients, so it is not a proper k-sparse classifier unless the "
        "measured nonzero count happens to be at most k. "
        + sklearn_note
    )


def main():
    """Run both scaling experiments, save artifacts, and print tables."""
    print(f"Using fixed random seed: {SEED}")
    print(f"sklearn available: {SKLEARN_AVAILABLE}")
    print(
        "Sparse grid baseline is approximate proper 0-1 search: "
        f"grid={WEIGHT_GRID.tolist()}"
    )

    scaling_d_settings = [(d, 2) for d in [6, 8, 10, 12, 14, 16]]
    scaling_k_settings = [(12, k) for k in [1, 2, 3, 4]]

    df_d = run_scaling_experiment(scaling_d_settings, seed_offset=0)
    df_k = run_scaling_experiment(scaling_k_settings, seed_offset=1000)

    df_d.to_csv("results_scaling_d.csv", index=False)
    df_k.to_csv("results_scaling_k.csv", index=False)

    save_runtime_plot(
        df_d,
        x_col="d",
        output_path="runtime_vs_d.png",
        title="Runtime scaling with d (k=2)",
    )
    save_runtime_plot(
        df_k,
        x_col="k",
        output_path="runtime_vs_k.png",
        title="Runtime scaling with k (d=12)",
    )
    save_accuracy_plot(
        df_d,
        x_col="d",
        output_path="validation_accuracy_vs_d.png",
        title="Validation agreement with d (k=2)",
    )
    save_accuracy_plot(
        df_k,
        x_col="k",
        output_path="validation_accuracy_vs_k.png",
        title="Validation agreement with k (d=12)",
    )

    print_latex_table(df_d, "LaTeX table: scaling in d")
    print_latex_table(df_k, "LaTeX table: scaling in k")
    print_interpretation()


if __name__ == "__main__":
    main()
