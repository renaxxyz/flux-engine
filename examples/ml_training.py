"""ML Training Pipeline Example."""

from flux import Pipeline, Step
from flux.retry import RetryPolicy


def load_dataset(ctx):
    """Load training dataset."""
    print("Loading dataset...")
    return {"X_train": list(range(100)), "y_train": list(range(100))}


def preprocess(ctx, X_train, y_train):
    """Preprocess features."""
    print("Preprocessing features...")
    X = [x / 100.0 for x in X_train["X_train"]]
    return {"X_processed": X, "y": y_train["y_train"]}


def train_model(ctx, X_processed, y):
    """Train the model."""
    print("Training model...")
    return {"model": "trained_model_v1", "accuracy": 0.95}


def evaluate(ctx, model):
    """Evaluate model performance."""
    print(f"Evaluating {model['model']}...")
    return {"final_accuracy": model["accuracy"], "status": "deployed"}


if __name__ == "__main__":
    retry = RetryPolicy(max_retries=3, backoff_factor=0.5)

    pipeline = Pipeline("ml-training") \
        .add(Step("load", load_dataset)) \
        .add(Step("preprocess", preprocess, depends_on=["load"])) \
        .add(Step("train", train_model, depends_on=["preprocess"], retry_policy=retry)) \
        .add(Step("evaluate", evaluate, depends_on=["train"]))

    result = pipeline.run()
    print(f"\nFinal accuracy: {result.get('evaluate')['final_accuracy']}")
