# Module 3: Skills + Steering

Give the agent workflow knowledge with **skills** (markdown procedures it loads on demand) and enforce business rules with **steering handlers** — a deterministic refund-workflow enforcer and an LLM-based tool-call review.

## What you'll build

- **Skills** — `SKILL.md` files the agent activates for step-by-step procedures.
- **Deterministic steering** — `RefundWorkflowHandler` blocks `process_refund` until `lookup_customer` and `get_order_history` have run.
- **LLM steering** — `ToolCallReviewHandler` asks a second model to check each tool call against the calls already made before the tool runs.

## Architecture

**Skills** are markdown procedures the agent discovers and loads on demand, so it follows the right steps without bloating the system prompt:

![Skills architecture](./images/skills-architecture.png)

**Steering handlers** sit in the loop and enforce rules — the deterministic `RefundWorkflowHandler` blocks refunds until prerequisites run, while the LLM-based `ToolCallReviewHandler` asks a second model to check each pending tool call:

![Steering flow](./images/steering-flow.png)

## Files

| File | Purpose |
|------|---------|
| `module-03-skills-steering.ipynb` | Walkthrough: skills, then both steering handlers |
| `steering_handlers.py` | `RefundWorkflowHandler` + `ToolCallReviewHandler` |
| `skills/` | `refund-processing`, `order-tracking`, `account-troubleshooting` |
| `customer_service_tools.py` | Mock tools (shared across modules) |

## How do I run it?

Open `module-03-skills-steering.ipynb` in **VS Code** or **JupyterLab** and run the cells top to bottom.

## Skills vs. steering

| | Skills | Steering handlers |
|--|--------|-------------------|
| Role | Suggest procedures | Enforce rules |
| Format | Markdown (`SKILL.md`) | Python handler |
| Binding | Optional, on demand | Always applied |

## What's next

**[Module 4: Session Managers](../04-session-managers/)** adds persistent memory so the agent remembers conversations across restarts.
