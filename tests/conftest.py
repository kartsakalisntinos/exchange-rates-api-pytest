import json
import pytest
from src.http import context
from src.logger import get_logger

logger = get_logger("pytest")


def pytest_sessionstart(session):
    logger.info("===== TEST SESSION STARTED =====")


def pytest_sessionfinish(session, exitstatus):
    logger.info(f"===== TEST SESSION FINISHED (exit code: {exitstatus}) =====")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item):
    # Reset per-test context
    context.last_request = None
    context.last_response = None

    logger.info(f"START TEST: {item.nodeid}")
    yield
    logger.info(f"END TEST: {item.nodeid}")


def pytest_runtest_logreport(report):
    if report.when == "call" and report.failed:
        logger.error(f"TEST FAILED: {report.nodeid}")

        if getattr(context, "last_request", None):
            logger.error(f"Last request URL: {context.last_request}")

        if getattr(context, "last_response", None):
            try:
                logger.error(
                    "Last response body:\n%s",
                    json.dumps(context.last_response.json(), indent=2)
                )
            except Exception:
                logger.error("Last response body is not JSON")


@pytest.fixture(scope="session")
def test_logger():
    return logger
