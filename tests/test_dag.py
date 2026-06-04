"""Tests for DAG."""

import pytest
from flux.dag import DAG, CycleDetectedError
from flux.step import Step


def make_step(name, deps=None):
    return Step(name, lambda ctx: None, depends_on=deps or [])


def test_dag_add_node():
    dag = DAG()
    dag.add_node(make_step("a"))
    assert "a" in dag
    assert len(dag) == 1


def test_dag_topological_sort():
    dag = DAG()
    dag.add_node(make_step("a"))
    dag.add_node(make_step("b", ["a"]))
    dag.add_node(make_step("c", ["b"]))
    dag.add_edge("a", "b")
    dag.add_edge("b", "c")
    order = dag.topological_sort()
    assert order.index("a") < order.index("b") < order.index("c")


def test_dag_parallel_steps():
    dag = DAG()
    dag.add_node(make_step("a"))
    dag.add_node(make_step("b"))
    dag.add_node(make_step("c", ["a", "b"]))
    dag.add_edge("a", "c")
    dag.add_edge("b", "c")
    levels = dag.execution_levels()
    assert len(levels) == 2
    assert set(levels[0]) == {"a", "b"}


def test_dag_cycle_detection():
    dag = DAG()
    dag.add_node(make_step("a"))
    dag.add_node(make_step("b"))
    dag._edges["a"].add("b")
    dag._edges["b"].add("a")
    dag._reverse_edges["b"].add("a")
    dag._reverse_edges["a"].add("b")
    with pytest.raises(CycleDetectedError):
        dag.topological_sort()


def test_dag_validate_missing_dep():
    dag = DAG()
    dag.add_node(Step("a", lambda ctx: None, depends_on=["missing"]))
    issues = dag.validate()
    assert any("missing" in i for i in issues)
