import argparse
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from google import genai

from agents.supervisor import SupervisorAgent

load_dotenv()

DEFAULT_MODEL = "gemini-2.5-flash"


def _build_client() -> genai.Client:
    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        print("Error: GOOGLE_API_KEY is not set. Add it to .env or export it.", file=sys.stderr)
        sys.exit(1)
    return genai.Client(api_key=api_key)


def _save_report(report: str) -> Path:
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    path = output_dir / f"{timestamp}.md"
    path.write_text(report)
    return path


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="main.py",
        description="Generate an advertising campaign brief using a multi-agent pipeline.",
    )
    parser.add_argument("prompt", help='Natural-language campaign prompt, e.g. "Italian launch of the 2026 Mercedes electric car"')
    args = parser.parse_args()

    model = os.environ.get("MODEL", DEFAULT_MODEL)
    client = _build_client()
    supervisor = SupervisorAgent(client, model)

    report = supervisor.run(args.prompt)

    saved_path = _save_report(report)
    print(f"[supervisor] report saved to {saved_path}", file=sys.stderr)
    print(report)


if __name__ == "__main__":
    main()
