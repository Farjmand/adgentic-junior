# Project Overview

We are building a text-only agent system that researches and proposes advertising campaigns for a
given prompt. The project is split into two directories:

- `backend/` — Django REST API and AI agent pipeline
- `frontend/` — React + TypeScript + Tailwind CSS chat interface

## General

- Backend stack: Python, Django
- Frontend stack: React, TypeScript, Tailwind CSS (Vite build tool)
- Follow clean code principles
- Use `uv` as the Python package manager (backend)
- Use `npm` as the JavaScript package manager (frontend)
- Follow TDD approach

## Project Structure

```text
interview-adgentic/
├── backend/          # All Python / Django code lives here
│   ├── adgentic/     # Django project package (settings, urls, wsgi)
│   ├── campaigns/    # Django app (API views)
│   ├── agents/       # AI agent pipeline (SupervisorAgent, LlmAgents)
│   ├── manage.py
│   ├── main.py       # CLI entry point
│   └── pyproject.toml
└── frontend/         # All React / TypeScript code lives here
    ├── src/
    │   ├── api/        # fetch wrappers for Django API
    │   ├── components/ # React UI components
    │   ├── App.tsx
    │   └── main.tsx
    ├── vite.config.ts  # proxies /api → http://localhost:8000
    └── package.json
```

## Running in Development

```bash
# Backend (Terminal 1)
cd backend
uv run python manage.py runserver

# Frontend (Terminal 2)
cd frontend
npm run dev
```

The frontend dev server runs at `http://localhost:5173` and proxies `/api/*` to Django on port 8000.

---

## Elegant Code Principles

These apply to both Python and TypeScript.

- **Brevity**: Eliminate duplication (DRY). When two implementations are equally valid, prefer the shorter one.
- **Simplicity**: Achieve functionality with minimal complexity. Remove redundant constructs.
- **Readability**: Use descriptive names. Write code as if it will be read by someone else in six months.
- **Modularity**: One clear responsibility per function, class, or component.
- **One-directional dependencies**: Avoid circular imports and circular component dependencies.
- **Limited vocabulary**: Use a small, consistent set of names and abstractions throughout the codebase.
- **Robustness**: Validate inputs at system boundaries (HTTP requests, user input, external APIs). Trust internal code.
- **Efficiency**: Use built-in language features and standard library before writing manual implementations.

---

## Python Clean Code Patterns

### Naming

- Use `snake_case` for variables, functions, and modules; `PascalCase` for classes.
- Name functions after what they return or do: `get_campaign_report`, `build_prompt`, `parse_response`.
- Avoid generic names like `data`, `result`, `obj`, `tmp`. Name what the value actually is.
- Boolean names should read as yes/no questions: `is_valid`, `has_error`, `can_retry`.

### Functions

- Keep functions short — if a function doesn't fit on one screen, split it.
- A function should do one thing. If the name contains "and", split it.
- Prefer returning early over deeply nested `if` blocks (guard clauses):

```python
# bad
def process(prompt):
    if prompt:
        if len(prompt) > 0:
            return run(prompt)

# good
def process(prompt):
    if not prompt:
        raise ValueError("prompt required")
    return run(prompt)
```

### Types and Data

- Use type hints on all function signatures (`def run(prompt: str) -> str:`).
- Use `dataclasses` or `TypedDict` for structured data — avoid plain `dict` for domain objects.
- Use `| None` (Python 3.10+) instead of `Optional[T]` for nullable types.

### Strings

- Prefer f-strings for interpolation: `f"Running agent with model {model}"`.
- Compute complex expressions before the f-string, not inside it.
- Use `.format()` only when reusing a template string across multiple call sites.
- Avoid the `%` operator.

### Exceptions

- Raise specific exceptions (`ValueError`, `RuntimeError`) with a clear message.
- Only catch exceptions you can handle; let others propagate.
- Never silence exceptions with bare `except: pass`.

### Django-Specific

- Keep views thin: parse the request, call a service function, return the response.
- Put business logic in `agents/` or a dedicated service layer, not in `views.py`.
- Use `JsonResponse` for API responses; set `status=` explicitly.
- Mark API views `@csrf_exempt` when consumed by a non-Django frontend.

---

## TypeScript / React Clean Code Patterns

### TS Naming

- Use `camelCase` for variables and functions; `PascalCase` for components, types, and interfaces.
- Name components after what they render: `ChatInput`, `CampaignReport`, `Spinner`.
- Name hooks after what they provide: `useCampaign`, `useFormState`.
- Avoid abbreviations: `campaign` not `cmpgn`, `isLoading` not `ldg`.

### Components

- One component per file; file name matches component name (`ChatInput.tsx`).
- Define an explicit `Props` interface for every component — no `any`.
- Keep components presentation-only when possible; lift state to the nearest owning parent.
- Avoid prop drilling more than two levels — pass a callback or lift the state instead.

```tsx
// bad — no type, inline object shape
function Spinner({ size }: { size: string }) { ... }

// good — explicit interface
interface SpinnerProps {
  size?: "sm" | "md" | "lg";
}
function Spinner({ size = "md" }: SpinnerProps) { ... }
```

### State and Side Effects

- Co-locate state with the component that owns it; don't hoist unnecessarily.
- Use `useState` for UI state; use `useReducer` when transitions have more than two branches.
- Never mutate state directly — always use the setter or dispatch.
- Derive computed values from state rather than storing them as additional state:

```tsx
// bad
const [items, setItems] = useState([]);
const [count, setCount] = useState(0); // redundant

// good
const [items, setItems] = useState([]);
const count = items.length; // derived
```

### Async and API Calls

- Put all `fetch` logic in `src/api/` — never inline `fetch` inside a component.
- Always handle loading, success, and error states explicitly.
- Use `async/await` over raw Promise chains.
- Type API responses: define an interface for every response shape, not `any`.

### Types

- Prefer `interface` for object shapes, `type` for unions and aliases.
- Use `unknown` instead of `any` for values whose type is genuinely unknown; narrow before use.
- Avoid type assertions (`as SomeType`) except at verified system boundaries.
- Enable `strict` mode in `tsconfig.json` — fix errors, don't disable rules.

### Styling

- All styles via Tailwind utility classes — no inline `style={{}}` props.
- Extract repeated class strings into a named variable or a small helper component.
- Use `@tailwindcss/typography` prose classes for rendered Markdown content.
