
import json

from utils import allure_environment


def test_should_generate_executor_file_for_github_actions(
    tmp_path,
    monkeypatch,
):
    monkeypatch.setattr(allure_environment, "BASE_DIR", tmp_path)

    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.setenv("GITHUB_WORKFLOW", "QA Automation CI")
    monkeypatch.setenv("GITHUB_RUN_NUMBER", "42")
    monkeypatch.setenv("GITHUB_RUN_ID", "123456")
    monkeypatch.setenv("GITHUB_REPOSITORY", "pdrodrigo/enterprise-qa-automation")
    monkeypatch.setenv("GITHUB_SERVER_URL", "https://github.com")

    allure_environment.generate_executor_file()

    executor_file = (
        tmp_path / "reports" / "allure-results" / "executor.json"
    )

    assert executor_file.exists()

    executor = json.loads(executor_file.read_text(encoding="utf-8"))

    assert executor["name"] == "GitHub Actions"
    assert executor["type"] == "github"
    assert executor["buildName"] == "QA Automation CI - Run #42"
    assert executor["buildOrder"] == 42
    assert executor["buildUrl"] == (
        "https://github.com/pdrodrigo/enterprise-qa-automation/actions/runs/123456"
    )
    assert executor["reportName"] == "Enterprise QA Automation - Allure Report"


def test_should_generate_executor_file_for_local_execution(
    tmp_path,
    monkeypatch,
):
    monkeypatch.setattr(allure_environment, "BASE_DIR", tmp_path)
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)

    allure_environment.generate_executor_file()

    executor_file = (
        tmp_path / "reports" / "allure-results" / "executor.json"
    )

    assert executor_file.exists()

    executor = json.loads(executor_file.read_text(encoding="utf-8"))

    assert executor["name"] == "Local Windows"
    assert executor["type"] == "local"
    assert executor["buildName"].startswith(
        "Enterprise QA Automation - "
    )
    assert executor["reportName"] == "Enterprise QA Automation - Allure Report"

