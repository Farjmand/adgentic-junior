import asyncio
import logging
import time
from datetime import datetime, timezone

from google.adk import Runner, Workflow
from google.adk.sessions import InMemorySessionService
from google.genai import types

from agents.brand import build as build_brand
from agents.compliance import build as build_compliance
from agents.creative import build as build_creative
from agents.research import build as build_research
from observability import PREVIEW_CHARS, agent_logger

_APP_NAME = "adgentic"
_PIPELINE_KEYS = ("research", "compliance", "brand", "creative")


def _extract_text(event) -> str:
    if not event.content or not event.content.parts:
        return ""
    return "".join(p.text for p in event.content.parts if getattr(p, "text", None))


class SupervisorAgent:
    def __init__(self, model: str) -> None:
        research = build_research(model)
        compliance = build_compliance(model)
        brand = build_brand(model)
        creative = build_creative(model)

        pipeline = Workflow(
            name="advertising_pipeline",
            edges=[
                ("START", research),
                (research, compliance),
                (compliance, brand),
                (brand, creative),
            ],
        )
        self._session_svc = InMemorySessionService()
        self._runner = Runner(
            node=pipeline,
            session_service=self._session_svc,
            app_name=_APP_NAME,
        )

    def run(self, user_prompt: str) -> str:
        return asyncio.run(self._run_async(user_prompt))

    async def _run_async(self, user_prompt: str) -> str:
        session = await self._session_svc.create_session(app_name=_APP_NAME, user_id="cli")
        new_message = types.Content(role="user", parts=[types.Part(text=user_prompt)])

        timers: dict[str, float] = {}
        active_author: str | None = None

        async for event in self._runner.run_async(
            user_id="cli", session_id=session.id, new_message=new_message
        ):
            author = event.author
            if not author:
                continue

            if author != active_author:
                active_author = author
                timers[author] = time.monotonic()
                agent_logger(author).info("starting")

            if event.is_final_response():
                elapsed = time.monotonic() - timers.get(author, 0.0)
                output = _extract_text(event)
                log = agent_logger(author)
                log.info(f"done. ({elapsed:.1f}s)")
                log.info(f"output preview:\n{output[:PREVIEW_CHARS]}")
                log.debug(f"full output:\n{output}")

        updated = await self._session_svc.get_session(
            app_name=_APP_NAME, user_id="cli", session_id=session.id
        )
        assert updated is not None, "Session disappeared after pipeline run"

        supervisor_log = logging.getLogger("supervisor")
        for key in _PIPELINE_KEYS:
            val = (updated.state.get(key) or "")[:200]
            supervisor_log.debug(f"state[{key}] → {val!r}")

        return self._assemble(user_prompt, updated.state)

    def _assemble(self, user_prompt: str, state: dict) -> str:
        timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        sections = "\n\n".join(state[k] for k in _PIPELINE_KEYS)
        return (
            f"# Advertising Campaign Brief: {user_prompt}\n"
            f"_Generated: {timestamp}_\n\n"
            f"{sections}\n"
        )
