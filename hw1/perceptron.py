"""Minimal Perceptron implementation for HW1."""

import numpy as np


def predict(w, x):
    """Return the Perceptron prediction in {-1, +1}."""
    score = np.dot(w, x)
    return 1 if score >= 0 else -1


def perceptron(X, y, max_passes=1):
    """Run the Perceptron algorithm over the data in order."""
    X = np.asarray(X, dtype=float)
    y = np.asarray(y)

    if X.ndim != 2:
        raise ValueError("X must have shape (n, d).")
    if y.ndim != 1:
        raise ValueError("y must have shape (n,).")
    if X.shape[0] != y.shape[0]:
        raise ValueError("X and y must contain the same number of examples.")
    if max_passes < 0:
        raise ValueError("max_passes must be nonnegative.")
    if not np.all(np.isin(y, (-1, 1))):
        raise ValueError("Labels must be encoded as -1 or +1.")

    n, d = X.shape
    w = np.zeros(d, dtype=float)
    mistakes = 0
    history = []

    for pass_num in range(max_passes):
        for i in range(n):
            x_i = X[i]
            y_i = int(y[i])
            pred = predict(w, x_i)
            made_mistake = pred != y_i

            if made_mistake:
                w = w + y_i * x_i
                mistakes += 1

            history.append(
                {
                    "pass": pass_num,
                    "index": i,
                    "true_label": y_i,
                    "pred_label": pred,
                    "mistake": made_mistake,
                    "weight_norm": float(np.linalg.norm(w)),
                    "weight": w.copy(),
                }
            )

    return w, mistakes, history


def _print_check_result(name, passed):
    """Print a simple pass/fail line for a verification check."""
    status = "PASSED" if passed else "FAILED"
    print(f"[{status}] {name}")


def check_predictions_are_binary():
    """Verify that predict always returns a label in {-1, +1}."""
    w = np.array([0.5, -1.0, 0.25])
    X = np.array(
        [
            [0.0, 0.0, 0.0],
            [2.0, -1.0, 1.0],
            [-3.0, 4.0, 0.5],
            [1.5, 1.5, -2.0],
        ]
    )
    preds = np.array([predict(w, x_i) for x_i in X], dtype=int)
    return bool(np.all(np.isin(preds, (-1, 1))))


def check_weight_changes_only_on_mistakes():
    """Verify that the weight update occurs exactly on mistakes."""
    X = np.array(
        [
            [1.0, 0.0],
            [0.0, 1.0],
            [-1.0, 0.0],
            [0.0, -1.0],
        ]
    )
    y = np.array([1, -1, -1, 1])

    _, _, history = perceptron(X, y, max_passes=1)
    previous_weight = np.zeros(X.shape[1], dtype=float)

    for step, record in enumerate(history):
        x_i = X[record["index"]]
        y_i = y[record["index"]]
        current_weight = record["weight"]

        if record["mistake"]:
            expected_weight = previous_weight + y_i * x_i
        else:
            expected_weight = previous_weight

        if not np.allclose(current_weight, expected_weight):
            return False

        previous_weight = current_weight

    return True


def check_hand_worked_dataset():
    """Verify a tiny update sequence that can be checked by hand."""
    X = np.array(
        [
            [1.0, 0.0],
            [0.0, 1.0],
            [-1.0, 0.0],
        ]
    )
    y = np.array([1, -1, -1])

    _, mistakes, history = perceptron(X, y, max_passes=1)

    expected_weights = [
        np.array([0.0, 0.0]),
        np.array([0.0, -1.0]),
        np.array([1.0, -1.0]),
    ]
    expected_preds = [1, 1, 1]
    expected_mistakes = [False, True, True]

    if mistakes != 2:
        return False

    for record, expected_weight, expected_pred, expected_mistake in zip(
        history,
        expected_weights,
        expected_preds,
        expected_mistakes,
    ):
        if record["pred_label"] != expected_pred:
            return False
        if record["mistake"] != expected_mistake:
            return False
        if not np.allclose(record["weight"], expected_weight):
            return False

    return True


def run_verification_checks():
    """Run lightweight Perceptron checks and print pass/fail results."""
    checks = [
        ("Predictions stay in {-1, +1}", check_predictions_are_binary()),
        ("Weights change only on mistakes", check_weight_changes_only_on_mistakes()),
        ("Hand-worked update sequence matches expectation", check_hand_worked_dataset()),
    ]

    for name, passed in checks:
        _print_check_result(name, passed)

    return all(passed for _, passed in checks)


if __name__ == "__main__":
    all_passed = run_verification_checks()
    if all_passed:
        print("All Perceptron checks passed.")
    else:
        print("Some Perceptron checks failed.")
