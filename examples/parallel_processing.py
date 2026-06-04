"""Parallel Data Processing Example."""

from flux import Pipeline, Step
from flux.executor import ParallelExecutor


def prepare(ctx):
    """Prepare data chunks."""
    return {"chunks": [[1, 2], [3, 4], [5, 6], [7, 8]]}


def process_a(ctx, chunks):
    """Process chunk A."""
    return {"sum_a": sum(chunks["chunks"][0]) + sum(chunks["chunks"][1])}


def process_b(ctx, chunks):
    """Process chunk B."""
    return {"sum_b": sum(chunks["chunks"][2]) + sum(chunks["chunks"][3])}


def merge(ctx, sum_a, sum_b):
    """Merge results."""
    total = sum_a["sum_a"] + sum_b["sum_b"]
    return {"total": total}


if __name__ == "__main__":
    pipeline = Pipeline("parallel-example") \
        .add(Step("prepare", prepare)) \
        .add(Step("process-a", process_a, depends_on=["prepare"])) \
        .add(Step("process-b", process_b, depends_on=["prepare"])) \
        .add(Step("merge", merge, depends_on=["process-a", "process-b"]))

    executor = ParallelExecutor(max_workers=2)
    result = pipeline.run(executor=executor)
    print(f"Total: {result.get('merge')['total']}")
