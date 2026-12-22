"""Keep the test suite from writing tracked files under data/ (issue #14)."""

import importlib

import pytest

# Module-level path constants that production code writes through. Tests
# redirect them into tmp_path so a test run never dirties the working tree.
_DATA_PATHS = {
    "risk.kill_switch": ("KILL_FILE", "SNAPSHOT_FILE"),
    "forecasting.ensemble": ("WEIGHTS_FILE",),
    "connectors.polymarket.executor": ("DB_PATH", "PAPER_DB_PATH"),
}


@pytest.fixture(autouse=True)
def isolate_data_files(tmp_path, monkeypatch):
    for module_name, attributes in _DATA_PATHS.items():
        try:
            module = importlib.import_module(module_name)
        except Exception:
            # Optional dependencies for this module are not installed; the
            # tests that need it will skip or fail on their own import.
            continue
        for attribute in attributes:
            if hasattr(module, attribute):
                monkeypatch.setattr(
                    module, attribute, str(tmp_path / f"{module_name}.{attribute}")
                )
