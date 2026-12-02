import runpy
from pathlib import Path
from unittest.mock import Mock

import pytest

import app as app_module


def test_search_sql_injection_returns_no_tasks(client):
    client.post("/tasks", json={"title": "Configurer la CI"})
    client.post("/tasks", json={"title": "Déployer en recette"})

    response = client.get("/tasks/search", query_string={"q": "' OR '1'='1"})

    assert response.status_code == 200
    assert response.get_json() == []


def test_search_handles_apostrophes(client):
    client.post("/tasks", json={"title": "Relire le travail de l'équipe"})
    client.post("/tasks", json={"title": "Autre tâche"})

    response = client.get("/tasks/search", query_string={"q": "l'équipe"})

    assert response.status_code == 200
    assert [task["title"] for task in response.get_json()] == [
        "Relire le travail de l'équipe"
    ]


def test_yaml_python_object_is_rejected_without_execution(client, monkeypatch):
    execute = Mock(return_value=0)
    monkeypatch.setattr("os.system", execute)
    document = '!!python/object/apply:os.system ["echo tp3c-test"]'

    response = client.post("/tasks/import", data=document, content_type="application/yaml")

    assert response.status_code == 400
    execute.assert_not_called()
    assert client.get("/tasks").get_json() == []


@pytest.mark.parametrize("document", ["[incomplet", "title: tâche", "123", "[[imbriqué]]"])
def test_invalid_yaml_import_is_rejected(client, document):
    response = client.post("/tasks/import", data=document, content_type="application/yaml")

    assert response.status_code == 400
    assert client.get("/tasks").get_json() == []


def test_yaml_title_list_is_still_imported(client):
    response = client.post(
        "/tasks/import",
        data="- Configurer la CI\n- Relire la PR\n",
        content_type="application/yaml",
    )

    assert response.status_code == 201
    assert response.get_json() == {"imported": 2}
    assert [task["title"] for task in client.get("/tasks").get_json()] == [
        "Configurer la CI",
        "Relire la PR",
    ]


@pytest.mark.parametrize("option, expected", [("debug", False), ("host", "127.0.0.1")])
def test_development_server_uses_safe_options(monkeypatch, option, expected):
    application = Mock()
    monkeypatch.setattr(app_module, "create_app", lambda: application)

    runpy.run_path(str(Path(__file__).resolve().parents[1] / "wsgi.py"), run_name="__main__")

    application.run.assert_called_once()
    assert application.run.call_args.kwargs[option] == expected
