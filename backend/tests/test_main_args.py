"""Unit tests for CLI argument parsing and log-level resolution in main.py."""

import pytest

from main import _resolve_log_level


class TestResolveLogLevel:
    def test_default_is_info(self):
        assert _resolve_log_level(verbose=False, env_level=None) == "INFO"

    def test_verbose_flag_gives_debug(self):
        assert _resolve_log_level(verbose=True, env_level=None) == "DEBUG"

    def test_env_level_overrides_default(self):
        assert _resolve_log_level(verbose=False, env_level="DEBUG") == "DEBUG"

    def test_env_level_warning_respected(self):
        assert _resolve_log_level(verbose=False, env_level="WARNING") == "WARNING"

    def test_verbose_flag_takes_precedence_over_env(self):
        assert _resolve_log_level(verbose=True, env_level="WARNING") == "DEBUG"
