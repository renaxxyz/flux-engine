# ⚡ Flux Engine

[![PyPI version](https://badge.fury.io/py/flux-engine.svg)](https://pypi.org/project/flux-engine/)
[![Python](https://img.shields.io/pypi/pyversions/flux-engine.svg)](https://pypi.org/project/flux-engine/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![CI](https://github.com/renaxxyz/flux-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/renaxxyz/flux-engine/actions)
[![codecov](https://codecov.io/gh/renaxxyz/flux-engine/branch/main/graph/badge.svg)](https://codecov.io/gh/renaxxyz/flux-engine)

**A powerful Python workflow automation engine for building AI/ML pipelines.**

Flux Engine provides DAG-based execution, parallel processing, retry policies, middleware support, and a plugin system — all in a clean, Pythonic API.

```python
from flux import Pipeline, Step

pipeline = Pipeline("data-pipeline") \
    .add(Step("fetch", fetch_data)) \
    .add(Step("transform", transform, depends_on=["fetch"])) \
    .add(Step("train", train_model, depends_on=["transform"])) \
    .add(Step("evaluate", evaluate, depends_on=["train"]))

result = pipeline.run({"dataset": "cifar10"})
```

## Features

- 🔀 **DAG-based Execution** — Automatic dependency resolution and topological sorting
- ⚡ **Parallel Processing** — Run independent steps concurrently with thread/process pools
- 🔄 **Retry Policies** — Configurable exponential backoff, max retries, and custom handlers
- 🧩 **Plugin System** — Extend functionality with custom plugins and hooks
- 📡 **Event Bus** — Reactive event-driven architecture for monitoring and logging
- 💾 **State Persistence** — Save and resume pipeline execution state
- 🎯 **Middleware** — Pre/post processing hooks for every step
- 📊 **Monitoring** — Real-time execution tracking and performance metrics
- 🔌 **Multiple Backends** — Local, Dask, and Ray execution backends
- 📝 **Serialization** — JSON and YAML pipeline definitions

## Installation

```bash
pip install flux-engine

# With optional backends
pip install flux-engine[dask]    # Dask distributed backend
pip install flux-engine[ray]     # Ray distributed backend
pip install flux-engine[all]     # All backends
```

## Quick Start

### Simple Pipeline

```python
from flux import Pipeline, Step

def extract(ctx):
    return {"data": [1, 2, 3, 4, 5]}

def transform(ctx, data):
    return {"processed": [x * 2 for x in data["data"]]}

def load(ctx, data):
    print(f"Loaded {len(data['processed'])} items")
    return {"status": "complete"}

pipeline = Pipeline("etl") \
    .add(Step("extract", extract)) \
    .add(Step("transform", transform, depends_on=["extract"])) \
    .add(Step("load", load, depends_on=["transform"]))

result = pipeline.run()
```

### Parallel Execution

```python
from flux import Pipeline, Step
from flux.executor import ParallelExecutor

pipeline = Pipeline("parallel-training") \
    .add(Step("prepare", prepare_data)) \
    .add(Step("train-model-a", train_a, depends_on=["prepare"])) \
    .add(Step("train-model-b", train_b, depends_on=["prepare"])) \
    .add(Step("train-model-c", train_c, depends_on=["prepare"])) \
    .add(Step("ensemble", ensemble, depends_on=[
        "train-model-a", "train-model-b", "train-model-c"
    ]))

executor = ParallelExecutor(max_workers=4)
result = pipeline.run(executor=executor)
```

### With Retry Policies

```python
from flux import Pipeline, Step
from flux.retry import RetryPolicy

retry = RetryPolicy(max_retries=3, backoff_factor=2.0, max_delay=60)

pipeline = Pipeline("api-pipeline") \
    .add(Step("fetch", fetch_from_api, retry_policy=retry)) \
    .add(Step("process", process_data, depends_on=["fetch"]))

result = pipeline.run()
```

### YAML Pipeline Definition

```yaml
# pipeline.yaml
name: ml-training
steps:
  - name: load-data
    func: my_module.load_data
    params:
      path: ./data/train.csv
  
  - name: preprocess
    func: my_module.preprocess
    depends_on: [load-data]
  
  - name: train
    func: my_module.train
    depends_on: [preprocess]
    params:
      epochs: 100
      lr: 0.001
  
  - name: evaluate
    func: my_module.evaluate
    depends_on: [train]
```

```python
from flux import Pipeline

pipeline = Pipeline.from_yaml("pipeline.yaml")
result = pipeline.run()
```

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Flux Engine                           │
├─────────────────────────────────────────────────────────┤
│  Pipeline Builder  →  DAG Resolver  →  Executor         │
│       │                   │                │            │
│   Step/Task          Topological      Local/Dask/Ray    │
│   Definition          Sort            Execution         │
│       │                   │                │            │
│   Middleware  ←────  Event Bus  ────→  Monitor          │
│       │                   │                │            │
│   Retry Policy      State Store      Serializer         │
└─────────────────────────────────────────────────────────┘
```

## API Reference

### Core Classes

| Class | Description |
|-------|-------------|
| `Pipeline` | Main pipeline builder with fluent API |
| `Step` | Individual task unit with dependencies |
| `Context` | Shared execution context across steps |
| `DAG` | Directed Acyclic Graph for dependency resolution |

### Execution

| Class | Description |
|-------|-------------|
| `Executor` | Base executor interface |
| `LocalExecutor` | Sequential local execution |
| `ParallelExecutor` | Thread/process pool execution |
| `DaskExecutor` | Dask distributed execution |
| `RayExecutor` | Ray distributed execution |

### Infrastructure

| Class | Description |
|-------|-------------|
| `RetryPolicy` | Configurable retry with backoff |
| `Middleware` | Pre/post processing hooks |
| `EventBus` | Event-driven monitoring |
| `StateStore` | Pipeline state persistence |
| `PluginManager` | Plugin discovery and loading |

## Examples

- [Basic ETL Pipeline](examples/basic_etl.py)
- [ML Training Pipeline](examples/ml_training.py)
- [Parallel Data Processing](examples/parallel_processing.py)
- [Custom Middleware](examples/custom_middleware.py)
- [Plugin System](examples/plugin_system.py)

## Contributing

We welcome contributions! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

```bash
git clone https://github.com/renaxxyz/flux-engine.git
cd flux-engine
pip install -e ".[dev]"
make test
```

## License

MIT License — see [LICENSE](LICENSE) for details.

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for release history.
