## Test Case Table

| Test Name                                          | Endpoint                         | Parameters                                | Validation Performed                                                                                                           |
| -------------------------------------------------- | -------------------------------- | ----------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| `test_verify_latest_rates_success`                 | `/latest/{base}`                 | Base currency (`USD`, `EUR`, `GBP`)       | Status code validation, schema validation via Pydantic, base currency correctness, exchange rate integrity |
| `test_pair_conversion_success`                     | `/pair/{base}/{target}/{amount}` | Currency pairs and amounts                | Status code validation, schema validation, positive conversion rate, floating-point tolerant conversion calculation            |
| `test_pair_conversion_result_matches_latest_rates` | `/latest` + `/pair`              | Currency pairs and amounts                | Cross-endpoint consistency validation using `/latest` as source of truth for `/pair` calculations                              |
| `test_historical_rates_not_available_on_plan`      | `/history/{base}/{date}`         | Multiple currencies and dates             | Negative testing for plan restriction                                |
| `test_supported_codes_success`                     | `/codes`                         | Expected currencies (`USD`, `EUR`, `GBP`) | Schema validation, ISO-style currency code validation                                |


## Validation Strategy

### Status Code Validation
All tests explicitly assert HTTP status codes to ensure the API returns expected success (`200`) or error responses

---

### Schema Validation (Pydantic)
Each endpoint response is validated against a dedicated Pydantic model to ensure:
- required fields are present
- data types are correct
- response structure matches the documented API contract

---

### Business Logic Validation
Tests validate key business rules, including:
- base currency rate equals `1`
- conversion rates and results are positive
- timestamps are logically ordered
- floating-point calculations use `pytest.approx` to handle precision safely
- The `/latest` endpoint is used as a source of truth to validate `/pair` conversion results, so as to avoid isolated endpoint validation.
- Plan-restricted endpoint (historical data) is validated for controlled failure behavior using explicit Pydantic error model.

## Running the Tests

This project uses **pytest** to execute automated API tests against the ExchangeRate API.  
Dependencies are managed via **`pyproject.toml`**.

Tests can be run at different verbosity levels depending on whether you want a clean summary or detailed debug output.

## Run the Full Test Suite (Standard Logging)

To execute **all tests** with standard informational logging:

python -m pytest --log-cli-level=INFO
(or)
python -m pytest tests/test_exchange_rates.py --log-cli-level=INFO

To execute **specific test** with extended informational logging:

python -m pytest tests/test_exchange_rates.py::test_pair_matches_latest_rates --log-cli-level=DEBUG


| Log Level | Description                        |
| --------- |------------------------------------|
| INFO      | High-level                         |
| DEBUG     | Will include request/response pair |


---

### Prerequisites

Ensure all dependencies defined in `pyproject.toml` are installed.

If you are using `pip`:

python -m pip install .

# Model-Based API Testing Architecture

## Overview

This project follows a **model-based testing architecture** to validate the **ExchangeRate API**.

Each API endpoint is represented by explicit **Pydantic models** that describe the expected structure of both **successful** and **error** responses.

Tests validate both contract and business, to the point where the endpoint can be relied to as the sole point of truth

---

## Architectural Principles

The architecture is built around the following principles:

---

### 1. Explicit API Contracts

- Each endpoint has a clearly defined **response contract** represented by a Pydantic model.
- If the API response changes, tests fail immediately at the **model validation layer**.
- Adding a new endpoint requires a .py file in src/api with the requests and it's model in models/<endpoint>/success.py and error.py

---

### 2. Layer based approach

Responsibilities are cleanly separated across layers:

| Layer      | Responsibility |
|-----------|----------------|
| API Layer | Builds endpoint URLs and executes HTTP requests |
| HTTP Layer | Handles requests, responses, retries, and logging |
| Models | Define response schemas and validation rules |
| Tests | Assert business logic and cross-endpoint consistency |

---

### 3. Negative-Test Friendly

- API helpers return `(status_code, payload)` instead of raising exceptions.
- Tests can explicitly validate **both success and error responses** (no crash on HTTP level if you don't get 200 OK back).

---

## Project Structure

## Logging & Observability

- Requests and responses are logged **centrally in the HTTP layer**
- **Debug-level logs** include full request and response payloads
- Logs are emitted **only when running with `DEBUG` level** enabled
- **Failed tests automatically log** the last request and response for rapid diagnosis

This approach provides **high observability** while keeping standard test output clean and focused.

---

## Why This Architecture Scales

This model-based approach scales cleanly and predictably because:

### Adding New Endpoints Requires Only

- A new **API helper**
- A new **Pydantic response model**
- A new **test file**

### Scaling Benefits

- Existing tests remain **unaffected**
- Error handling remains **consistent across endpoints**
- Contract changes are **immediately visible and enforced**
- Validation logic is **reusable and centralized**
- Tests stay focused on **behavior**, not implementation details

This makes the architecture well-suited for **growing APIs**, **long-term maintenance**, and **continuous integration pipelines**.

---

## Configuration & Runtime Setup

Test configuration and runtime behavior are initialized using pytest session hooks defined in **conftest.py**, reading them from **config/settings.py**.
Per-test execution resets shared HTTP context to guarantee isolation and accurate failure diagnostics.
When a test fails, the framework automatically logs the last request and response payload to aid debugging without requiring manual instrumentation.