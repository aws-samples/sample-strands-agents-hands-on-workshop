"""
Steering handlers for the customer service agent deployment.
"""

import re
from strands.vended_plugins.steering import (
    SteeringHandler, LLMSteeringHandler,
    Proceed, Guide, ToolSteeringAction,
    LedgerProvider,
)


class RefundWorkflowHandler(SteeringHandler):
    """Deterministic handler: enforce refund workflow ordering.

    Rules:
    1. Must look up the customer before processing a refund
    2. Must check order history before processing a refund
    """

    name = "refund-workflow"

    def __init__(self):
        super().__init__(context_providers=[LedgerProvider()])

    async def steer_before_tool(self, *, agent, tool_use, **kwargs) -> ToolSteeringAction:
        if tool_use.get("name") != "process_refund":
            return Proceed(reason="Not a refund operation")

        ledger = self.steering_context.data.get("ledger", {})
        tool_calls = ledger.get("tool_calls", [])

        customer_verified = any(
            c["tool_name"] == "lookup_customer" and c["status"] == "success"
            for c in tool_calls
        )
        if not customer_verified:
            return Guide(
                reason="You must look up the customer with lookup_customer "
                "before processing a refund."
            )

        order_checked = any(
            c["tool_name"] == "get_order_history" and c["status"] == "success"
            for c in tool_calls
        )
        if not order_checked:
            return Guide(
                reason="You must check the order history with get_order_history "
                "before processing a refund."
            )

        return Proceed(reason="Refund workflow validated")


class ToneGuardrailHandler(LLMSteeringHandler):
    """LLM-based handler: checks each pending tool call against communication guidelines."""

    name = "tone-guardrail"

    def __init__(self):
        super().__init__(
            system_prompt="""You are reviewing a tool call a customer service agent is about to make.
Check it against these customer communication guidelines:

- Only act on what the customer actually asked for
- Don't take actions the agent has not explained to the customer
- Don't refund more than the order amount the system confirmed

If the call violates any of these, provide specific guidance on what to fix."""
        )


tone_handler = ToneGuardrailHandler()
