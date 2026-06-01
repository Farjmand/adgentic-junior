"""Integration smoke test: full pipeline with a patched Gemini model."""

import re
from unittest.mock import patch

import pytest
from google.adk.models.google_llm import Gemini
from google.adk.models.llm_response import LlmResponse
from google.genai import types

from agents.supervisor import SupervisorAgent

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

    return fake_generate, call_count


def test_pipeline_produces_all_section_headers(tmp_path, monkeypatch):
    monkeypatch.setenv("GOOGLE_API_KEY", "fake-key")
    monkeypatch.chdir(tmp_path)
    fake_generate, _ = _make_fake_generate()

    with patch.object(Gemini, "generate_content_async", fake_generate):
        supervisor = SupervisorAgent("gemini-2.5-flash")
        report = supervisor.run("Italian launch of the 2026 Mercedes electric car")

    for header in SECTION_HEADERS:
        assert header in report, f"Missing section: {header}"


def test_pipeline_report_has_title_and_timestamp(tmp_path, monkeypatch):
    monkeypatch.setenv("GOOGLE_API_KEY", "fake-key")
    monkeypatch.chdir(tmp_path)
    fake_generate, _ = _make_fake_generate()

    with patch.object(Gemini, "generate_content_async", fake_generate):
        supervisor = SupervisorAgent("gemini-2.5-flash")
        report = supervisor.run("test prompt")

    assert "# Advertising Campaign Brief:" in report
    assert "_Generated:" in report
    assert re.search(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", report)


def test_pipeline_calls_each_agent_once(tmp_path, monkeypatch):
    monkeypatch.setenv("GOOGLE_API_KEY", "fake-key")
    monkeypatch.chdir(tmp_path)
    fake_generate, call_count = _make_fake_generate()

    with patch.object(Gemini, "generate_content_async", fake_generate):
        supervisor = SupervisorAgent("gemini-2.5-flash")
        supervisor.run("test prompt")

    assert call_count[0] == 4
