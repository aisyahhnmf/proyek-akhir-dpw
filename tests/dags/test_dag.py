import pytest

pytest.importorskip("airflow")
from airflow.models import DagBag  # noqa: E402


def test_dag_loads_with_linear_dependencies():
    bag = DagBag("dags", include_examples=False)
    assert not bag.import_errors
    dag = bag.dags["air_quality_pipeline"]
    order = ["ingest", "validate", "transform", "load", "quality", "analyze"]
    assert set(dag.task_ids) == set(order)
    for up, down in zip(order, order[1:]):
        assert down in dag.task_dict[up].downstream_task_ids
