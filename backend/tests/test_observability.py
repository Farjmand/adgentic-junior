"""Unit tests for the observability module (logging setup and agent_logger)."""

import logging
import sys

import pytest


class TestConfigureLogging:
    def teardown_method(self):
        root = logging.getLogger()
        for h in root.handlers[:]:
            h.close()
        root.handlers.clear()
        root.setLevel(logging.WARNING)

    def test_sets_requested_level_on_root_logger(self):
        from observability import configure_logging

        configure_logging("INFO")
        assert logging.getLogger().level == logging.INFO

    def test_debug_level(self):
        from observability import configure_logging

        configure_logging("DEBUG")
        assert logging.getLogger().level == logging.DEBUG

    def test_warning_level(self):
        from observability import configure_logging

        configure_logging("WARNING")
        assert logging.getLogger().level == logging.WARNING

    def test_adds_stderr_stream_handler(self):
        from observability import configure_logging

        configure_logging("INFO")
        root = logging.getLogger()
        stderr_handlers = [
            h for h in root.handlers
            if isinstance(h, logging.StreamHandler)
            and not isinstance(h, logging.FileHandler)
            and h.stream is sys.stderr
        ]
        assert len(stderr_handlers) == 1

    def test_handler_format_includes_level_and_name(self, capfd):
        from observability import configure_logging

        configure_logging("INFO")
        logging.getLogger("research").info("hello")
        captured = capfd.readouterr()
        assert "INFO" in captured.err
        assert "research" in captured.err
        assert "hello" in captured.err

    def test_no_file_handler_when_log_file_none(self):
        from observability import configure_logging

        configure_logging("INFO", log_file=None)
        file_handlers = [h for h in logging.getLogger().handlers if isinstance(h, logging.FileHandler)]
        assert len(file_handlers) == 0

    def test_adds_file_handler_when_log_file_set(self, tmp_path):
        from observability import configure_logging

        log_file = tmp_path / "trace.log"
        configure_logging("DEBUG", log_file=log_file)
        file_handlers = [h for h in logging.getLogger().handlers if isinstance(h, logging.FileHandler)]
        assert len(file_handlers) == 1
        assert log_file.exists()

    def test_file_handler_writes_log_lines(self, tmp_path):
        from observability import configure_logging

        log_file = tmp_path / "trace.log"
        configure_logging("DEBUG", log_file=log_file)
        logging.getLogger("brand").debug("trace this")
        logging.getLogger("brand").handlers  # flush
        for h in logging.getLogger().handlers:
            h.flush()
        assert "trace this" in log_file.read_text()

    def test_warning_level_suppresses_info(self, capfd):
        from observability import configure_logging

        configure_logging("WARNING")
        logging.getLogger("agent").info("should not appear")
        assert "should not appear" not in capfd.readouterr().err

    def test_warning_level_passes_warning(self, capfd):
        from observability import configure_logging

        configure_logging("WARNING")
        logging.getLogger("agent").warning("should appear")
        assert "should appear" in capfd.readouterr().err


class TestAgentLogger:
    def test_returns_logger_with_given_name(self):
        from observability import agent_logger

        log = agent_logger("research")
        assert log.name == "research"

    def test_is_stdlib_logger(self):
        from observability import agent_logger

        assert isinstance(agent_logger("compliance"), logging.Logger)

    def test_different_agents_get_different_loggers(self):
        from observability import agent_logger

        assert agent_logger("brand") is not agent_logger("creative")

    def test_same_name_returns_same_logger(self):
        from observability import agent_logger

        assert agent_logger("research") is agent_logger("research")
