import argparse
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

from agents.supervisor import SupervisorAgent
from observability import configure_logging

load_dotenv()

DEFAULT_MODEL = "gemini-2.5-flash"


def _resolve_log_level(verbose: bool, env_level: str | None) -> str:
    if verbose:
        return "DEBUG"
    return env_level or "INFO"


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
    parser.add_argument(
        "prompt",
        help='Natural-language campaign prompt, e.g. "Italian launch of the 2026 Mercedes electric car"',
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable debug logging (full agent output + state snapshots)",
    )
    args = parser.parse_args()

    if not os.environ.get("GOOGLE_API_KEY"):
        print("Error: GOOGLE_API_KEY is not set. Add it to .env or export it.", file=sys.stderr)
        sys.exit(1)

    log_level = _resolve_log_level(
        verbose=args.verbose,
        env_level=os.environ.get("LOG_LEVEL"),
    )
    log_file = Path(os.environ["LOG_FILE"]) if os.environ.get("LOG_FILE") else None
    configure_logging(log_level, log_file)

    model = os.environ.get("MODEL", DEFAULT_MODEL)
    supervisor = SupervisorAgent(model)

    report = supervisor.run(args.prompt)

    saved_path = _save_report(report)
    print(f"[supervisor] report saved to {saved_path}", file=sys.stderr)
    print(report)


if __name__ == "__main__":
    main()
