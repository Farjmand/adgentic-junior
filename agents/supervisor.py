import asyncio
import sys
from datetime import datetime, timezone

from google.adk import Runner, Workflow
from google.adk.sessions import InMemorySessionService
from google.genai import types

from agents.brand import build as build_brand
from agents.compliance import build as build_compliance
from agents.creative import build as build_creative
from agents.research import build as build_research

_APP_NAME = "adgentic"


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

        async for event in self._runner.run_async(
            user_id="cli", session_id=session.id, new_message=new_message
        ):
            if event.is_final_response() and event.author:
                print(f"[{event.author}] done.", file=sys.stderr)

        updated = await self._session_svc.get_session(
            app_name=_APP_NAME, user_id="cli", session_id=session.id
        )
        assert updated is not None, "Session disappeared after pipeline run"
        return self._assemble(user_prompt, updated.state)

    def _assemble(self, user_prompt: str, state: dict) -> str:
        timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        sections = "\n\n".join(state[k] for k in ("research", "compliance", "brand", "creative"))
        return (
            f"# Advertising Campaign Brief: {user_prompt}\n"
            f"_Generated: {timestamp}_\n\n"
            f"{sections}\n"
        )
