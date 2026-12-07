
import numpy as np

from scipy.special import expit


def initialize_parameters(n_features):
    """
    Initialize a binary Logistic Regression model.

    Every department will receive identical initial parameters.
    """

    return {
        "weights": np.zeros(n_features, dtype=np.float64),
        "bias": 0.0
    }


def predict_probabilities(X, parameters):
    """
    Calculate the probability of class 1.
    """

    weights = parameters["weights"]
    bias = parameters["bias"]

    logits = np.asarray(X @ weights).reshape(-1) + bias

    return expit(logits)


def predict(X, parameters, threshold=0.5):
    """
    Generate binary predictions.
    """

    probabilities = predict_probabilities(X, parameters)

    return (probabilities >= threshold).astype(int)


def calculate_loss(X, y, parameters, l2=0.001):
    """
    Binary cross-entropy loss with L2 regularization.
    """

    weights = parameters["weights"]
    bias = parameters["bias"]

    logits = np.asarray(X @ weights).reshape(-1) + bias

    # Numerically stable binary cross-entropy
    loss = np.mean(np.logaddexp(0, logits) - y * logits)

    regularization = (l2 / 2) * np.sum(weights ** 2)

    return float(loss + regularization)


def train_local_model(
    X,
    y,
    initial_parameters,
    global_parameters=None,
    learning_rate=0.05,
    epochs=50,
    l2=0.001,
    mu=0.0
):
    """
    Train a local binary Logistic Regression model.

    FedAvg:
        Set mu = 0.

    FedProx:
        Set mu > 0 and provide global_parameters.

    Every local client starts from initial_parameters.
    """

    if mu < 0:
        raise ValueError("mu cannot be negative.")

    if mu > 0 and global_parameters is None:
        raise ValueError(
            "FedProx requires global_parameters."
        )

    y = np.asarray(y, dtype=np.float64).reshape(-1)

    if X.shape[0] != len(y):
        raise ValueError("Feature and target sizes do not match.")

    if not np.isin(y, [0, 1]).all():
        raise ValueError("Targets must contain only 0 and 1.")

    if X.shape[0] == 0:
        raise ValueError("Training dataset is empty.")

    if X.shape[1] != len(initial_parameters["weights"]):
        raise ValueError("Model feature dimensions do not match.")

    # Copy parameters so the original global model is untouched.
    weights = initial_parameters["weights"].copy()
    bias = float(initial_parameters["bias"])

    if global_parameters is not None:
        global_weights = global_parameters["weights"].copy()
        global_bias = float(global_parameters["bias"])
    else:
        global_weights = None
        global_bias = None

    n_samples = X.shape[0]

    for _ in range(epochs):

        logits = np.asarray(X @ weights).reshape(-1) + bias
        probabilities = expit(logits)

        errors = probabilities - y

        # Gradient of binary cross-entropy
        weight_gradient = (
            np.asarray(X.T @ errors).reshape(-1) / n_samples
        )

        bias_gradient = np.mean(errors)

        # L2 regularization
        weight_gradient += l2 * weights

        # FedProx proximal penalty
        if mu > 0:
            weight_gradient += mu * (weights - global_weights)
            bias_gradient += mu * (bias - global_bias)

        # Gradient descent update
        weights -= learning_rate * weight_gradient
        bias -= learning_rate * bias_gradient

    updated_parameters = {
        "weights": weights,
        "bias": float(bias)
    }

    final_loss = calculate_loss(
        X,
        y,
        updated_parameters,
        l2=l2
    )

    return updated_parameters, final_loss

