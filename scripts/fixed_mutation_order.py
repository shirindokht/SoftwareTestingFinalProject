"""Run collected pytest items in ascending, case-sensitive node ID order."""

import json
import os
from pathlib import Path

import pytest


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_collection_modifyitems(items):
    # Apply the policy after pytest and other collection hooks select items.
    result = yield
    items.sort(key=lambda item: item.nodeid)
    return result


def pytest_collection_finish(session):
    mutant = os.environ.get("MUTANT_UNDER_TEST", "")
    if not mutant.startswith("app."):
        return
    audit = Path("fixed-order-audit")
    audit.mkdir(exist_ok=True)
    (audit / f"{mutant}.json").write_text(
        json.dumps([item.nodeid for item in session.items]) + "\n"
    )
