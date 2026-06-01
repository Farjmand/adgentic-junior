# Adgentic — Multi-Agent Advertising Campaign System

## 1. Objective

Build a text-only CLI tool that accepts a natural-language advertising campaign prompt and returns a structured Markdown report produced by a four-agent pipeline orchestrated by a Supervisor agent.

**Target users**: Marketing strategists and product teams who want a fast AI-generated campaign brief.

**Success looks like**: Running `python main.py "Italian launch of the 2026 Mercedes electric car"` produces a coherent, section-structured `.md` report in `./output/` covering research, compliance, brand, and creative perspectives.

---

## 2. Commands

| Command | Description |
|---|---|
| `python main.py "<prompt>"` | Run the full agent pipeline and produce a report |
| `python main.py --help` | Show usage |

**Environment variables** (via `.env`):

| Variable | Required | Description |
|---|---|---|
| `GOOGLE_API_KEY` | Yes | Google AI Studio API key |
| `MODEL` | No | Gemini model override (default: `gemini-2.5-flash`) |

---

## 3. Project Structure

```
interview-adgentic/
├── main.py                  # CLI entry point — parse args, invoke Supervisor
├── agents/
│   ├── __init__.py
│   ├── base.py              # BaseAgent ABC: __init__(client, model) + run(context) -> str
│   ├── supervisor.py        # SupervisorAgent: runs the pipeline, assembles report
│   ├── research.py          # ResearchAgent
│   ├── compliance.py        # ComplianceAgent
│   ├── brand.py             # BrandAgent
│   └── creative.py          # CreativeAgent
├── prompts/
│   ├── research.txt         # System prompt for ResearchAgent
│   ├── compliance.txt       # System prompt for ComplianceAgent
│   ├── brand.txt            # System prompt for BrandAgent
│   └── creative.txt         # System prompt for CreativeAgent
├── output/                  # Generated reports (git-ignored)
├── requirements.txt
├── .env.example
└── SPEC.md
```

---

## 4. Architecture & Code Style

### Agent base class (`agents/base.py`)

```python
from abc import ABC, abstractmethod
from google import genai

class BaseAgent(ABC):
    def __init__(self, client: genai.Client, model: str, system_prompt: str):
        self.client = client
        self.model = model
        self.system_prompt = system_prompt

    @abstractmethod
    def run(self, context: dict) -> str:
        """Receive accumulated context, return agent output as a string."""
```

### Pipeline context object

A plain `dict` passed through each agent in sequence:

```python
context = {
    "user_prompt": str,        # original user input
    "research": str | None,    # ResearchAgent output
    "compliance": str | None,  # ComplianceAgent output
    "brand": str | None,       # BrandAgent output
    "creative": str | None,    # CreativeAgent output
}
```

### Sequential pipeline order

```
Research → Compliance → Brand → Creative
```

Each agent receives the original prompt plus all prior agents' outputs as accumulated context. The Supervisor assembles the final Markdown report.

### LLM call pattern (each agent)

```python
response = self.client.models.generate_content(
    model=self.model,
    contents=self._build_prompt(context),
    config=types.GenerateContentConfig(
        system_instruction=self.system_prompt,
    ),
)
return response.text
```

### Code style rules

- Python 3.11+
- Full type annotations on all public functions
- No class-level state mutation beyond `__init__`
- Prompts live in `prompts/*.txt` files, never inline strings
- `.env` loaded via `python-dotenv`; fail fast with a clear error if `GOOGLE_API_KEY` is missing
- Progress messages go to `stderr`, final report goes to `stdout`
- `output/` directory is auto-created if absent

---

## 5. System Prompts

Each agent has a dedicated `.txt` file in `prompts/`. Agents are passed the accumulated prior context so each can build on the previous agent's work.

| Agent | Prompt focus |
|---|---|
| **Research** | Identify market trends, target audience, competitive landscape, and key insights for the campaign |
| **Compliance** | Flag legal and brand-safety considerations for the relevant markets, referencing the research findings |
| **Brand** | Define tone of voice, visual language descriptors, and brand values, using research and compliance outputs |
| **Creative** | Propose 2-3 campaign concepts (headline, tagline, core message, channel strategy) grounded in all prior outputs |

Each prompt instructs the agent to return a clean Markdown section with a clear heading (e.g., `## Research Findings`).

---

## 6. Output

The Supervisor assembles a single Markdown report with four sections, one per agent:

```markdown
# Advertising Campaign Brief: <user prompt>
_Generated: <ISO timestamp>_

## Research Findings
...

## Compliance Notes
...

## Brand Guidelines
...

## Creative Concepts
...
```

The report is:
- Printed to **stdout**
- Saved to **`./output/<ISO-timestamp>.md`** (directory auto-created)

---

## 7. Testing Strategy

- **Unit tests** (`tests/test_agents.py`): mock `genai.Client`, assert each agent receives correct context keys and returns a string.
- **Integration smoke test** (`tests/test_pipeline.py`): run the full pipeline on a short prompt and assert the output file is created and contains all four section headers.
- Test runner: `pytest` (no Django test runner).

---

## 8. Boundaries

| Always do | Ask first | Never do |
|---|---|---|
| Validate `GOOGLE_API_KEY` present at startup | Before adding a new dependency | Make HTTP calls outside the Gemini SDK |
| Print agent progress to stderr | Before changing the sequential order | Mix agent logic with prompt strings |
| Auto-create `./output/` dir if absent | Before adding a persistence or DB layer | Use blocking calls inside an async context |
| Fail fast with a clear error message | | Hardcode model names — use env var |
