import logging
import pytest

def pytest_sessionstart(session):
    logging.disable(logging.CRITICAL)
    logging.basicConfig(level=logging.CRITICAL, force=True)
    root = logging.getLogger()
    for h in list(root.handlers):
        root.removeHandler(h)
    root.addHandler(logging.NullHandler())

@pytest.fixture(autouse=True, scope="session")
def reenable_after_session():
    yield
    logging.disable(logging.NOTSET)
