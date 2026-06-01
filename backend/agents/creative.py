from pathlib import Path

from google.adk.agents import LlmAgent


def build(model: str) -> LlmAgent:
    instruction = (Path(__file__).parent.parent / "prompts" / "creative.txt").read_text()
    return LlmAgent(name="creative", model=model, instruction=instruction, output_key="creative")
