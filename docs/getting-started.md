# Getting Started

## Installation

```bash
pip install flux-engine
```

## Your First Pipeline

```python
from flux import Pipeline, Step

pipeline = Pipeline("hello") \
    .add(Step("greet", lambda ctx: "Hello, World!"))

result = pipeline.run()
print(result.get("greet"))  # Hello, World!
```

## Dependencies

Steps can depend on other steps. The dependency output is passed as kwargs:

```python
def fetch(ctx):
    return {"data": [1, 2, 3]}

def process(ctx, data):
    return {"result": sum(data["data"])}

pipeline = Pipeline("deps") \
    .add(Step("fetch", fetch)) \
    .add(Step("process", process, depends_on=["fetch"]))
```

## Error Handling

Configure retry policies for unreliable steps:

```python
from flux.retry import RetryPolicy

retry = RetryPolicy(max_retries=3, backoff_factor=2.0)
Step("api-call", call_api, retry_policy=retry)
```
