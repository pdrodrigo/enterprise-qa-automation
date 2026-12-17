# Enterprise QA Automation Framework

[![CI](https://github.com/pdrodrigo/enterprise-qa-automation/actions/workflows/ci.yml/badge.svg)](https://github.com/pdrodrigo/enterprise-qa-automation/actions/workflows/ci.yml)

A scalable and maintainable test automation framework for API and UI testing, built with Python and modern QA engineering practices.

## Overview

This project demonstrates an enterprise-oriented test automation architecture focused on reliability, maintainability, testability, and code quality.

It includes API and UI automation, reusable test infrastructure, a mock API application, schema validation, automated reporting, and a continuous integration pipeline.

## Tech Stack

- Python 3.12+
- Pytest
- Playwright
- Requests
- Flask
- JSON Schema
- Allure Report
- Ruff
- GitHub Actions

## Project Structure

```text
enterprise-qa-automation/
├── clients/                 # API clients
├── config/                  # Environment and settings
├── core/                    # Shared API and browser infrastructure
├── mock_api/                # Mock API application
├── pages/                   # Page Object Model
├── test_data/
│   └── schemas/              # JSON schemas
├── tests/
│   ├── api/                 # API and mock API tests
│   ├── ui/                  # UI automation tests
│   └── conftest.py          # Shared pytest fixtures
├── utils/                    # Utilities and reporting helpers
├── reports/                  # Allure results and reports
├── .github/
│   └── workflows/             # CI workflows
├── pyproject.toml
└── requirements.txt
```

## Features

### API Automation

- Reusable API client
- GET, POST, PUT, and DELETE request testing
- Request and response validation
- JSON Schema validation
- API test fixtures
- Mock API for controlled testing scenarios

### UI Automation

- Playwright browser automation
- Page Object Model
- Task creation and completion
- Task removal
- Filtering tasks by status
- Browser lifecycle management

### Mock API

The project includes a Flask-based mock API to support isolated and repeatable testing.

It provides:

- API routes for test scenarios
- Authentication handling
- Request validation
- Reusable test fixtures

### Reporting

- Allure test reports
- Test execution metadata
- Environment information
- CI-generated report artifacts

## Getting Started

### Requirements

- Python 3.12+
- Git
- Java 21 for Allure Report
- Node.js 22 for Allure CLI installation through npm (optional if already installed)

### Installation

Clone the repository:

```bash
git clone https://github.com/pdrodrigo/enterprise-qa-automation.git
cd enterprise-qa-automation
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Linux / WSL:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
python -m playwright install chromium
```

Configure environment variables using `.env.example` as a reference.

## Test Execution

Run the complete test suite:

```bash
python -m pytest -v
```

Run API tests:

```bash
python -m pytest tests/api -v
```

Run UI tests:

```bash
python -m pytest tests/ui -v
```

## Code Quality

Run Ruff:

```bash
ruff check .
```

## Test Coverage

The CI pipeline enforces **100% test coverage** for the configured production modules:

- `clients`
- `config`
- `core`
- `mock_api`
- `pages`
- `utils`

Run the coverage check locally:

```bash
python -m pytest \
  --cov=clients \
  --cov=config \
  --cov=core \
  --cov=mock_api \
  --cov=pages \
  --cov=utils \
  --cov-report=term-missing \
  --cov-fail-under=100
```

## Allure Reports

Generate Allure test results:

```bash
python -m pytest --alluredir=reports/allure-results
```

Generate the HTML report:

```bash
allure generate reports/allure-results --clean -o reports/allure-report
```

Open the report:

```bash
allure open reports/allure-report
```

## Continuous Integration and Reporting

GitHub Actions automatically runs the CI pipeline on pushes and pull requests targeting `main`.

The pipeline includes:

- Code quality checks with Ruff
- Automated test execution
- 100% coverage enforcement for configured production modules
- Allure report generation
- Allure report artifacts for execution analysis
- Automatic deployment of the Allure HTML report to GitHub Pages on pushes to `main`

The GitHub Pages deployment publishes the test report, not the application itself.

## Demo Applications

- UI: [Playwright TodoMVC](https://demo.playwright.dev/todomvc/)
- API: [JSONPlaceholder](https://jsonplaceholder.typicode.com)

## Roadmap

### Implemented

- [x] API automation
- [x] UI automation
- [x] Page Object Model
- [x] Reusable API client
- [x] Mock API application
- [x] JSON Schema validation
- [x] Allure reporting
- [x] Environment and execution metadata
- [x] GitHub Actions CI pipeline
- [x] Allure report publication to GitHub Pages
- [x] 100% coverage enforcement for configured production modules

### In Progress

- [ ] Release Candidate 1.0.0 validation
- [ ] Technical validation and architecture review
- [ ] Framework pilot and adoption planning

### Planned

- [ ] Docker integration
- [ ] Mutation testing in CI
