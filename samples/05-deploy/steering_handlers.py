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


class ToolCallReviewHandler(LLMSteeringHandler):
    """LLM-based handler: checks each pending tool call against the ledger of earlier calls."""

    name = "tool-call-review"

    def __init__(self):
        super().__init__(
            system_prompt="""You are reviewing a tool call a customer service agent is about to make.
Base your decision only on the ledger of earlier tool calls and the pending call.

- process_refund: the ledger must show a successful get_order_history call, and the
  refund amount must not be higher than that order's amount in the result. If it is,
  guide the agent to use the amount from the order history.
- Any tool: if the same tool already succeeded with the same arguments, guide the agent
  to reuse that result instead of calling it again.
- Otherwise, proceed.

When you guide, say exactly what to fix."""
        )


review_handler = ToolCallReviewHandler()
