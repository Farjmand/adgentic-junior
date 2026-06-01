from pathlib import Path

from google.adk.agents import LlmAgent


def build(model: str) -> LlmAgent:
    instruction = (Path(__file__).parent.parent / "prompts" / "research.txt").read_text()
    return LlmAgent(name="research", model=model, instruction=instruction, output_key="research")
