from pathlib import Path

from google.adk.agents import LlmAgent


def build(model: str) -> LlmAgent:
    instruction = (Path(__file__).parent.parent / "prompts" / "brand.txt").read_text()
    return LlmAgent(name="brand", model=model, instruction=instruction, output_key="brand")
