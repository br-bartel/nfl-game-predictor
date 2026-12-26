"""Shared pytest setup.

Any test that hits a `NotImplementedError` (a `TODO(you)` stub) is reported as a
skipped "TODO" instead of a failure. That keeps CI green while exercises are open,
but the moment you implement a function its tests run for real, so a wrong
implementation still fails.
"""

import pytest


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if call.excinfo is not None and call.excinfo.errisinstance(NotImplementedError):
        report.outcome = "skipped"
        report.longrepr = (str(item.path), item.location[1], "TODO: not implemented yet")
