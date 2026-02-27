"""Pytest configuration."""
import pytest

pytest_plugins = ("pytest_asyncio",)


def pytest_configure(config):
    """Register custom markers."""
    config.addinivalue_line(
        "markers", "asyncio: mark test as async (used by pytest-asyncio)"
    )
