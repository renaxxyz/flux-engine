"""Tests for Pipeline."""

import pytest
from flux.pipeline import Pipeline, PipelineError, PipelineResult
from flux.step import Step


def test_pipeline_create():
    p = Pipeline("test")
    assert p.name == "test"
    assert len(p.steps) == 0


def test_pipeline_add_step():
    p = Pipeline("test").add(Step("a", lambda ctx: 1))
    assert len(p.steps) == 1


def test_pipeline_duplicate_step():
    p = Pipeline("test").add(Step("a", lambda ctx: 1))
    with pytest.raises(ValueError, match="already exists"):
        p.add(Step("a", lambda ctx: 2))


def test_pipeline_fluent_api():
    p = Pipeline("test") \
        .add(Step("a", lambda ctx: 1)) \
        .add(Step("b", lambda ctx: 2, depends_on=["a"]))
    assert len(p.steps) == 2


def test_pipeline_run():
    def fetch(ctx):
        return {"data": 42}
    
    def process(ctx, data):
        return {"result": data["data"] * 2}
    
    p = Pipeline("test") \
        .add(Step("fetch", fetch)) \
        .add(Step("process", process, depends_on=["fetch"]))
    
    result = p.run()
    assert result.success
    assert result.get("process") == {"result": 84}


def test_pipeline_run_with_initial():
    p = Pipeline("test") \
        .add(Step("double", lambda ctx: ctx.get("x") * 2))
    result = p.run({"x": 21})
    assert result.get("double") == 42


def test_pipeline_validation_empty():
    p = Pipeline("empty")
    with pytest.raises(PipelineError):
        p.run()


def test_pipeline_dry_run():
    p = Pipeline("test").add(Step("a", lambda ctx: 1))
    result = p.run(dry_run=True)
    assert result.dry_run


def test_pipeline_result_summary():
    p = Pipeline("test").add(Step("a", lambda ctx: 1))
    result = p.run()
    summary = result.summary()
    assert summary["pipeline"] == "test"
    assert summary["success"] is True
