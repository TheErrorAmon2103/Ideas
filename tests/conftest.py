"""Shared pytest configuration: the --runslow flag for the tissue numerics guard."""
import pytest


def pytest_addoption(parser):
    parser.addoption("--runslow", action="store_true", default=False,
                     help="also run the slow tissue simulation guards (~25 min)")


def pytest_configure(config):
    config.addinivalue_line("markers", "slow: needs a full tissue simulation")


def pytest_collection_modifyitems(config, items):
    if config.getoption("--runslow"):
        return
    skip = pytest.mark.skip(reason="slow; pass --runslow to include")
    for item in items:
        if "slow" in item.keywords:
            item.add_marker(skip)
