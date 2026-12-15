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

    executor_file = tmp_path / "reports" / "allure-results" / "executor.json"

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

    executor_file = tmp_path / "reports" / "allure-results" / "executor.json"

    assert executor_file.exists()

    executor = json.loads(executor_file.read_text(encoding="utf-8"))

    assert executor["name"] == "Local Linux"
    assert executor["type"] == "local"
    assert executor["buildName"].startswith("Enterprise QA Automation - ")
    assert executor["reportName"] == "Enterprise QA Automation - Allure Report"


def test_should_generate_environment_file(tmp_path, monkeypatch):
    monkeypatch.setattr(allure_environment, "BASE_DIR", tmp_path)

    allure_environment.generate_environment_file()

    environment_file = (
        tmp_path / "reports" / "allure-results" / "environment.properties"
    )

    assert environment_file.exists()

    content = environment_file.read_text(encoding="utf-8")

    assert "Python_Version=" in content
    assert "Operating_System=" in content
    assert "Pytest_Version=" in content
    assert "Playwright_Version=" in content
    assert "Browser=" in content
    assert "Headless=" in content


def test_should_generate_metadata_in_custom_results_directory(tmp_path):
    results_dir = tmp_path / "allure-results-final"

    allure_environment.generate_environment_file(results_dir)
    allure_environment.generate_executor_file(results_dir)

    assert (results_dir / "environment.properties").exists()
    assert (results_dir / "executor.json").exists()
