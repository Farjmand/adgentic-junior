from unittest.mock import MagicMock, patch

import pytest

from agents.brand import BrandAgent
from agents.compliance import ComplianceAgent
from agents.creative import CreativeAgent
from agents.research import ResearchAgent


def _mock_client(text: str = "mock output") -> MagicMock:
    client = MagicMock()
    response = MagicMock()
    response.text = text
    client.models.generate_content.return_value = response
    return client


BASE_CONTEXT = {
    "user_prompt": "test campaign",
    "research": "research output",
    "compliance": "compliance output",
    "brand": "brand output",
    "creative": None,
}


class TestResearchAgent:
    def test_run_returns_string(self):
        agent = ResearchAgent(_mock_client("## Research Findings\nsome text"), "model", "sys")
        result = agent.run({"user_prompt": "test", "research": None, "compliance": None, "brand": None, "creative": None})
        assert isinstance(result, str)
        assert result == "## Research Findings\nsome text"

    def test_run_passes_user_prompt_to_llm(self):
        client = _mock_client()
        agent = ResearchAgent(client, "model", "sys")
        agent.run({"user_prompt": "my prompt", "research": None, "compliance": None, "brand": None, "creative": None})
        call_kwargs = client.models.generate_content.call_args
        contents = call_kwargs.kwargs.get("contents") or call_kwargs.args[1]
        assert "my prompt" in contents


class TestComplianceAgent:
    def test_run_returns_string(self):
        agent = ComplianceAgent(_mock_client("## Compliance Notes\nok"), "model", "sys")
        result = agent.run(BASE_CONTEXT)
        assert isinstance(result, str)

    def test_run_includes_research_in_prompt(self):
        client = _mock_client()
        agent = ComplianceAgent(client, "model", "sys")
        agent.run(BASE_CONTEXT)
        call_kwargs = client.models.generate_content.call_args
        contents = call_kwargs.kwargs.get("contents") or call_kwargs.args[1]
        assert "research output" in contents


class TestBrandAgent:
    def test_run_returns_string(self):
        agent = BrandAgent(_mock_client("## Brand Guidelines\nok"), "model", "sys")
        result = agent.run(BASE_CONTEXT)
        assert isinstance(result, str)

    def test_run_includes_compliance_in_prompt(self):
        client = _mock_client()
        agent = BrandAgent(client, "model", "sys")
        agent.run(BASE_CONTEXT)
        call_kwargs = client.models.generate_content.call_args
        contents = call_kwargs.kwargs.get("contents") or call_kwargs.args[1]
        assert "compliance output" in contents


class TestCreativeAgent:
    def test_run_returns_string(self):
        agent = CreativeAgent(_mock_client("## Creative Concepts\nok"), "model", "sys")
        result = agent.run(BASE_CONTEXT)
        assert isinstance(result, str)

    def test_run_includes_brand_in_prompt(self):
        client = _mock_client()
        agent = CreativeAgent(client, "model", "sys")
        agent.run(BASE_CONTEXT)
        call_kwargs = client.models.generate_content.call_args
        contents = call_kwargs.kwargs.get("contents") or call_kwargs.args[1]
        assert "brand output" in contents
