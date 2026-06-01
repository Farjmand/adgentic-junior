# Adgentic

A CLI tool that generates structured advertising campaign briefs using a four-agent pipeline powered by Google Gemini via the [Google ADK](https://google.github.io/adk-docs/).

## How it works

A `SupervisorAgent` orchestrates four specialist agents in sequence:

```
Research → Compliance → Brand → Creative
```

Each agent receives the original prompt plus all prior agents' outputs as context. The final report is a single Markdown file assembled from all four sections.

## Quick start

**Prerequisites**: Python 3.11+, [`uv`](https://docs.astral.sh/uv/), a [Google AI Studio](https://aistudio.google.com/app/apikey) API key.

```bash
cp .env.example .env
# Add your GOOGLE_API_KEY to .env

uv run python main.py "Italian launch of the 2026 Mercedes electric car"
```

The report is printed to stdout and saved to `./output/<timestamp>.md`.

## CLI reference

```
python main.py "<prompt>" [-v]
```

| Flag | Description |
|---|---|
| `<prompt>` | Natural-language campaign brief request (required) |
| `-v`, `--verbose` | Enable debug logging (full agent output + state snapshots) |

## Environment variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `GOOGLE_API_KEY` | Yes | — | Google AI Studio API key |
| `MODEL` | No | `gemini-2.5-flash` | Gemini model override |
| `LOG_LEVEL` | No | `INFO` | Log level (`DEBUG`, `INFO`, `WARNING`) |
| `LOG_FILE` | No | — | Path to write structured log output |

## Running tests

```bash
uv run pytest
```

## Project structure

```
interview-adgentic/
├── main.py                 # CLI entry point
├── observability.py        # Structured logging helpers
├── agents/
│   ├── supervisor.py       # Orchestrates the pipeline, assembles the report
│   ├── research.py         # Market trends and audience insights
│   ├── compliance.py       # Legal and brand-safety considerations
│   ├── brand.py            # Tone, visual language, brand values
│   └── creative.py         # Campaign concepts, headlines, channel strategy
├── prompts/
│   ├── research.txt
│   ├── compliance.txt
│   ├── brand.txt
│   └── creative.txt
├── tests/
└── output/                 # Generated reports (git-ignored)
```

## Deploying to Railway

Set `GOOGLE_API_KEY` and `CAMPAIGN_PROMPT` as environment variables in your Railway service, then deploy. See [`railway.toml`](railway.toml) for build and deploy configuration.
