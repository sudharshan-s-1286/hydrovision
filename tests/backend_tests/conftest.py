import sys
import os
import logging

import pytest

# Add backend to path so we can import app
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "backend"))

from app import app as flask_app  # noqa: E402

# ---------------------------------------------------------------------------
# Logging setup – write test results to test_history.log
# ---------------------------------------------------------------------------
LOG_DIR = os.path.join(os.path.dirname(__file__), "..", "logs")
os.makedirs(LOG_DIR, exist_ok=True)

test_logger = logging.getLogger("test_history")
test_logger.setLevel(logging.INFO)
if not test_logger.handlers:
    fh = logging.FileHandler(os.path.join(LOG_DIR, "test_history.log"))
    fh.setFormatter(logging.Formatter("%(asctime)s | %(message)s"))
    test_logger.addHandler(fh)


@pytest.fixture
def client():
    """Flask test client fixture."""
    flask_app.config["TESTING"] = True
    with flask_app.test_client() as c:
        yield c


@pytest.fixture(autouse=True)
def log_test_result(request):
    """Log every test outcome to test_history.log."""
    yield
    outcome = "PASSED" if request.node.rep_call.passed else "FAILED"
    test_logger.info(f"{request.node.name} | {outcome}")


# pytest hook to store test report on the item for the fixture above
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    import pluggy
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)
