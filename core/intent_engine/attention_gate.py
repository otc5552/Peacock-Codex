"""AttentionGate – routes a request to the appropriate agent and performs a
self‑review loop.

The public entry point is the asynchronous ``route`` method which receives the
raw request dictionary coming from ``backend/agent_api.py``. The flow is:

1. **Select agent** – either ``request["agent_name"]`` (if supplied) or the
   intent classifier based on ``request["text"]``.
2. **Execute the agent**.
3. If the response contains an ``error`` key, invoke ``ReflectionAgent`` to
   generate a reflection.
4. Pass the reflection (and the original request) to ``DebugAgent`` which
   attempts to fix the problem (e.g., by adjusting code, adding imports, etc.).
5. Retry the original agent with the potentially‑fixed request.
6. Return the final successful response (or the last error if it cannot be
   resolved).

All agents are obtained from ``agents.registry.AgentRegistry`` which guarantees
singleton instances. ``Permission`` checks are performed inside each agent via
``BaseAgent.check_permission``.
"""

from __future__ import annotations

from typing import Any, Dict

from core.intent_engine.intent_classifier import IntentClassifier
from agents.registry import AgentRegistry


class AttentionGate:
    """Central routing and self‑review orchestrator.

    The class is deliberately lightweight – it does not maintain state and can
    be used directly from FastAPI endpoints.
    """

    @staticmethod
    async def _run_agent(name: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Retrieve the agent by *name* and invoke its ``handle`` method.

        ``payload`` is passed unchanged.  Any exception raised by the agent is
        caught and transformed into an ``{"error": <msg>}`` dictionary so that
        the self‑review loop can react uniformly.
        """
        try:
            agent = AgentRegistry.get(name)
            return await agent.handle(payload)
        except Exception as exc:  # pragma: no cover – defensive fallback
            return {"error": str(exc)}

    @staticmethod
    async def route(request: Dict[str, Any]) -> Dict[str, Any]:
        """Public entry point used by ``backend/agent_api.py``.

        Parameters
        ----------
        request:
            Dictionary that must contain ``text`` (the user prompt).  Optional
            keys:
            * ``agent_name`` – force a specific agent.
            * any other keys are forwarded to the selected agent.
        """
        # ------------------------------------------------------------------
        # 1️⃣ Determine which agent should handle the request.
        # ------------------------------------------------------------------
        agent_name: str | None = request.get("agent_name")
        if not agent_name:
            # Fallback to intent classification based on the textual prompt.
            text = request.get("text", "")
            agent_name = IntentClassifier.classify(text)

        # ------------------------------------------------------------------
        # 2️⃣ Execute the primary agent.
        # ------------------------------------------------------------------
        primary_response = await AttentionGate._run_agent(agent_name, request)

        # If there is no error, we are done.
        if "error" not in primary_response:
            return primary_response

        # ------------------------------------------------------------------
        # 3️⃣ Reflection – ask the ReflectionAgent to analyse the failure.
        # ------------------------------------------------------------------
        reflection_payload = {
            "original_request": request,
            "original_response": primary_response,
            "agent_name": agent_name,
        }
        reflection_resp = await AttentionGate._run_agent("reflection", reflection_payload)
        reflection = reflection_resp.get("reflection", "")

        # ------------------------------------------------------------------
        # 4️⃣ Debug – feed the reflection (and optionally the original code) to
        #    the DebugAgent which attempts to produce a corrected snippet.
        # ------------------------------------------------------------------
        debug_payload: Dict[str, Any] = {"code": request.get("code", ""), "timeout": 30}
        # Include the reflection as a comment to give the debugger context.
        if reflection:
            debug_payload["code"] = f"# Reflection: {reflection}\n" + debug_payload["code"]
        debug_resp = await AttentionGate._run_agent("debug", debug_payload)

        # If the debugger succeeded (no error key), replace the original code.
        if "error" not in debug_resp:
            # Update the original request with the potentially fixed code.
            fixed_request = dict(request)
            fixed_request["code"] = debug_resp.get("stdout", "") or debug_resp.get("stderr", "")
            # ------------------------------------------------------------------
            # 5️⃣ Retry the primary agent with the fixed request.
            # ------------------------------------------------------------------
            retry_resp = await AttentionGate._run_agent(agent_name, fixed_request)
            return retry_resp

        # ------------------------------------------------------------------
        # 6️⃣ If we reach this point the self‑review loop could not resolve the
        #    issue – return the original error enriched with reflection info.
        # ------------------------------------------------------------------
        enriched = dict(primary_response)
        enriched["reflection"] = reflection
        enriched["debug_attempt"] = debug_resp.get("error")
        return enriched
