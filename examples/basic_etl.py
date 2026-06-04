"""Basic ETL Pipeline Example."""

from flux import Pipeline, Step


def extract(ctx):
    """Extract data from source."""
    print("Extracting data...")
    return {"records": [
        {"name": "Alice", "age": 30},
        {"name": "Bob", "age": 25},
        {"name": "Charlie", "age": 35},
    ]}


def transform(ctx, records):
    """Transform data."""
    print(f"Transforming {len(records['records'])} records...")
    return {"processed": [
        {**r, "age_group": "young" if r["age"] < 30 else "adult"}
        for r in records["records"]
    ]}


def load(ctx, processed):
    """Load data to destination."""
    data = processed["processed"]
    print(f"Loading {len(data)} records...")
    for r in data:
        print(f"  {r['name']}: {r['age_group']}")
    return {"loaded": len(data)}


if __name__ == "__main__":
    pipeline = Pipeline("etl-example") \
        .add(Step("extract", extract)) \
        .add(Step("transform", transform, depends_on=["extract"])) \
        .add(Step("load", load, depends_on=["transform"]))

    result = pipeline.run()
    print(f"\nPipeline: {result.success}")
    print(f"Duration: {result.total_duration:.3f}s")
