"""Tests for observability behaviour in the supervisor event loop."""

import logging
from unittest.mock import patch

import pytest
from google.adk.models.google_llm import Gemini
from google.adk.models.llm_response import LlmResponse
from google.genai import types

from agents.supervisor import SupervisorAgent, _extract_text

AGENTS = ("research", "compliance", "brand", "creative")
SECTION_HEADERS = [
    "## Research Findings",
    "## Compliance Notes",
    "## Brand Guidelines",
    "## Creative Concepts",
]


def _make_fake_generate():
    call_count = [0]

    async def fake_generate(self, llm_request, stream=False):
        text = SECTION_HEADERS[call_count[0] % len(SECTION_HEADERS)] + "\nSome content."
        call_count[0] += 1
        yield LlmResponse(
            content=types.Content(role="model", parts=[types.Part(text=text)]),
            turn_complete=True,
        )

    return fake_generate


class TestExtractText:
    def test_extracts_text_from_parts(self):
        event_content = types.Content(
            role="model", parts=[types.Part(text="hello"), types.Part(text=" world")]
        )

        class FakeEvent:
            content = event_content

        assert _extract_text(FakeEvent()) == "hello world"

    def test_returns_empty_string_for_no_content(self):
        class FakeEvent:
            content = None

        assert _extract_text(FakeEvent()) == ""

    def test_returns_empty_string_for_empty_parts(self):
        class FakeEvent:
            content = types.Content(role="model", parts=[])

        assert _extract_text(FakeEvent()) == ""

    def test_skips_parts_without_text_attribute(self):
        class PartNoText:
            pass

        class FakeEvent:
            content = types.Content(role="model", parts=[PartNoText()])

        assert _extract_text(FakeEvent()) == ""


class TestSupervisorLogging:
    def test_logs_starting_for_each_agent_at_info(self, tmp_path, monkeypatch, caplog):
        monkeypatch.setenv("GOOGLE_API_KEY", "fake-key")
        monkeypatch.chdir(tmp_path)
        fake_generate = _make_fake_generate()

        with patch.object(Gemini, "generate_content_async", fake_generate):
            with caplog.at_level(logging.INFO):
                SupervisorAgent("gemini-2.5-flash").run("test prompt")

        for agent in AGENTS:
            assert any(
                r.name == agent and "starting" in r.message for r in caplog.records
            ), f"Expected 'starting' log from agent '{agent}'"

    def test_logs_done_with_timing_for_each_agent(self, tmp_path, monkeypatch, caplog):
        monkeypatch.setenv("GOOGLE_API_KEY", "fake-key")
        monkeypatch.chdir(tmp_path)
        fake_generate = _make_fake_generate()

        with patch.object(Gemini, "generate_content_async", fake_generate):
            with caplog.at_level(logging.INFO):
                SupervisorAgent("gemini-2.5-flash").run("test prompt")

        for agent in AGENTS:
            assert any(
                r.name == agent and "done." in r.message for r in caplog.records
            ), f"Expected 'done.' log from agent '{agent}'"

    def test_logs_output_preview_at_info(self, tmp_path, monkeypatch, caplog):
        monkeypatch.setenv("GOOGLE_API_KEY", "fake-key")
        monkeypatch.chdir(tmp_path)
        fake_generate = _make_fake_generate()

        with patch.object(Gemini, "generate_content_async", fake_generate):
            with caplog.at_level(logging.INFO):
                SupervisorAgent("gemini-2.5-flash").run("test prompt")

        preview_records = [r for r in caplog.records if "output preview" in r.message]
        assert len(preview_records) == 4, "Expected one output preview per agent"

    def test_logs_full_output_at_debug(self, tmp_path, monkeypatch, caplog):
        monkeypatch.setenv("GOOGLE_API_KEY", "fake-key")
        monkeypatch.chdir(tmp_path)
        fake_generate = _make_fake_generate()

        with patch.object(Gemini, "generate_content_async", fake_generate):
            with caplog.at_level(logging.DEBUG):
                SupervisorAgent("gemini-2.5-flash").run("test prompt")

        full_records = [r for r in caplog.records if "full output" in r.message]
        assert len(full_records) == 4, "Expected one full output log per agent"

    def test_logs_state_snapshots_at_debug(self, tmp_path, monkeypatch, caplog):
        monkeypatch.setenv("GOOGLE_API_KEY", "fake-key")
        monkeypatch.chdir(tmp_path)
        fake_generate = _make_fake_generate()

        with patch.object(Gemini, "generate_content_async", fake_generate):
            with caplog.at_level(logging.DEBUG):
                SupervisorAgent("gemini-2.5-flash").run("test prompt")

        state_records = [r for r in caplog.records if "state[" in r.message]
        assert len(state_records) == 4, "Expected one state snapshot per pipeline key"
        for key in AGENTS:
            assert any(f"state[{key}]" in r.message for r in state_records)

    def test_no_preview_logged_above_info(self, tmp_path, monkeypatch, caplog):
        monkeypatch.setenv("GOOGLE_API_KEY", "fake-key")
        monkeypatch.chdir(tmp_path)
        fake_generate = _make_fake_generate()

        with patch.object(Gemini, "generate_content_async", fake_generate):
            with caplog.at_level(logging.WARNING):
                SupervisorAgent("gemini-2.5-flash").run("test prompt")

        assert not any("output preview" in r.message for r in caplog.records)
