
from sklearn.linear_model import LogisticRegression


def create_logistic_regression_model():
    """
    Create the baseline Logistic Regression model.

    Both prediction tasks and all federated clients
    will use the same model configuration.
    """

    model = LogisticRegression(
        solver="lbfgs",
        max_iter=1000,
        C=1.0,
        class_weight=None,
        random_state=42
    )

    return model
