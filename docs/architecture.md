# Architecture

## Core Components

### Pipeline
The top-level orchestrator. Builds a DAG from steps and manages execution.

### Step
Atomic unit of work. Has a name, callable, dependencies, and optional retry policy.

### DAG
Directed Acyclic Graph for dependency resolution. Supports topological sort
and parallel execution level detection.

### Executor
Execution backend abstraction. Implementations:
- `LocalExecutor` — Sequential
- `ParallelExecutor` — Thread/process pool
- `DaskExecutor` — Distributed via Dask
- `RayExecutor` — Distributed via Ray

### Context
Thread-safe shared state. Steps read dependencies from context and write results.

### EventBus
Publish-subscribe system for monitoring pipeline events.

### Middleware
Hooks for cross-cutting concerns (logging, timing, validation).

### StateStore
Persists pipeline state for resumability.
