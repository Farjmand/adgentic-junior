"""Unit tests: ADK LlmAgent configuration for each specialist."""

from google.adk.agents import LlmAgent

from agents.brand import build as build_brand
from agents.compliance import build as build_compliance
from agents.creative import build as build_creative
from agents.research import build as build_research

MODEL = "gemini-2.5-flash"


class TestResearchAgent:
    def test_returns_llm_agent(self):
        assert isinstance(build_research(MODEL), LlmAgent)

    def test_name_and_output_key(self):
        agent = build_research(MODEL)
        assert agent.name == "research"
        assert agent.output_key == "research"

    def test_instruction_loaded(self):
        assert len(build_research(MODEL).instruction) > 0


class TestComplianceAgent:
    def test_returns_llm_agent(self):
        assert isinstance(build_compliance(MODEL), LlmAgent)

    def test_name_and_output_key(self):
        agent = build_compliance(MODEL)
        assert agent.name == "compliance"
        assert agent.output_key == "compliance"

    def test_instruction_loaded(self):
        assert len(build_compliance(MODEL).instruction) > 0


class TestBrandAgent:
    def test_returns_llm_agent(self):
        assert isinstance(build_brand(MODEL), LlmAgent)

    def test_name_and_output_key(self):
        agent = build_brand(MODEL)
        assert agent.name == "brand"
        assert agent.output_key == "brand"

    def test_instruction_loaded(self):
        assert len(build_brand(MODEL).instruction) > 0


class TestCreativeAgent:
    def test_returns_llm_agent(self):
        assert isinstance(build_creative(MODEL), LlmAgent)

    def test_name_and_output_key(self):
        agent = build_creative(MODEL)
        assert agent.name == "creative"
        assert agent.output_key == "creative"

    def test_instruction_loaded(self):
        assert len(build_creative(MODEL).instruction) > 0
