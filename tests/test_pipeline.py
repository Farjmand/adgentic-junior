"""Integration smoke test: full pipeline with a mocked Gemini client."""

import re
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from agents.supervisor import SupervisorAgent


SECTION_HEADERS = [
    "## Research Findings",
    "## Compliance Notes",
    "## Brand Guidelines",
    "## Creative Concepts",
]


def _make_client() -> MagicMock:
    """Return a mock client whose generate_content echoes a plausible section header."""
    call_count = [0]
    headers = SECTION_HEADERS

    def fake_generate(model, contents, config=None):
        response = MagicMock()
        response.text = headers[call_count[0] % len(headers)] + "\nSome content."
        call_count[0] += 1
        return response

    client = MagicMock()
    client.models.generate_content.side_effect = fake_generate
    return client


def test_pipeline_produces_all_section_headers(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    client = _make_client()
    supervisor = SupervisorAgent(client, "model")

    report = supervisor.run("Italian launch of the 2026 Mercedes electric car")

    for header in SECTION_HEADERS:
        assert header in report, f"Missing section: {header}"


def test_pipeline_report_has_title_and_timestamp(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    client = _make_client()
    supervisor = SupervisorAgent(client, "model")

    report = supervisor.run("test prompt")

    assert "# Advertising Campaign Brief:" in report
    assert "_Generated:" in report
    assert re.search(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", report)


def test_pipeline_calls_each_agent_once(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    client = _make_client()
    supervisor = SupervisorAgent(client, "model")

    supervisor.run("test prompt")

    assert client.models.generate_content.call_count == 4
