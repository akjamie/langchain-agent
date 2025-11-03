from typing import Optional, List, Dict, Any, Literal
from pydantic import BaseModel, Field
import json

class PendingAction(BaseModel):
    """Action awaiting human approval in HITL scenarios"""
    action_name: str = Field(description="Name of the tool/action to execute")
    args: Dict[str, Any] = Field(description="Arguments for the action")
    description: Optional[str] = Field(None, description="Human-readable description")
    allowed_decisions: List[str] = Field(description="List of allowed decisions (e.g., ['approve', 'reject'])")
    interrupt_id: Optional[str] = Field(None, description="Unique interrupt identifier")


class AgentResponse(BaseModel):
    """
    Universal AI Agent Response Schema with HITL Support

    Handles three scenarios:
    1. Complete responses (status="complete")
    2. Human-in-the-loop interrupts (status="pending_approval")
    3. Errors (status="error")
    """

    # Response status
    status: Literal["complete", "pending_approval", "error"] = Field(
        default="complete",
        description="Response status: complete, pending_approval (HITL), or error"
    )

    # Primary response (use ONE of these)
    answer: Optional[str] = Field(None, description="Text response for Q&A, explanations, etc.")
    data: Optional[Dict[str, Any]] = Field(None, description="Structured data for lists, objects, etc.")

    # Human-in-the-Loop fields
    pending_actions: Optional[List[PendingAction]] = Field(
        None,
        description="Actions awaiting human approval (when status='pending_approval')"
    )

    # Error handling
    success: bool = Field(default=True, description="Whether the request succeeded")
    error: Optional[str] = Field(None, description="Error message if success=False or status='error'")

    # Optional metadata
    sources: Optional[List[str]] = Field(None, description="URLs or source names cited")
    confidence: Optional[float] = Field(None, ge=0.0, le=1.0, description="Confidence score")

    # Execution context
    thread_id: Optional[str] = Field(None, description="Thread/conversation ID for stateful agents")
    checkpoint_id: Optional[str] = Field(None, description="Checkpoint ID for resuming")

    def __repr__(self) -> str:
        """Clean string representation for print()"""
        parts = []

        # Status indicator
        if self.status == "pending_approval":
            status = "⏸ PENDING APPROVAL"
        elif self.success:
            status = "✓ SUCCESS"
        else:
            status = "✗ ERROR"
        parts.append(f"[{status}]")

        # Pending actions
        if self.pending_actions:
            parts.append("\n\n🔔 Actions Awaiting Approval:")
            for i, action in enumerate(self.pending_actions, 1):
                parts.append(f"\n  {i}. {action.action_name}")
                parts.append(f"\n     Args: {json.dumps(action.args, indent=10)}")
                parts.append(f"\n     Allowed: {', '.join(action.allowed_decisions)}")

        # Main content
        if self.answer:
            parts.append(f"\n\n{self.answer}")

        if self.data:
            parts.append(f"\n\nData: {json.dumps(self.data, indent=2)}")

        # Error
        if self.error:
            parts.append(f"\n\n❌ Error: {self.error}")

        # Metadata
        meta = []
        if self.confidence is not None:
            meta.append(f"confidence={self.confidence:.2f}")
        if self.sources:
            meta.append(f"sources={len(self.sources)}")
        if self.thread_id:
            meta.append(f"thread={self.thread_id[:8]}...")

        if meta:
            parts.append(f"\n\n({', '.join(meta)})")

        return "".join(parts)

    def _repr_html_(self) -> str:
        """Rich HTML representation for Jupyter notebooks"""
        # Status badge
        if self.status == "pending_approval":
            badge = '<span style="background-color: #f59e0b; color: white; padding: 2px 8px; border-radius: 4px; font-size: 12px;">⏸ PENDING APPROVAL</span>'
            border_color = "#f59e0b"
        elif self.success:
            badge = '<span style="background-color: #10b981; color: white; padding: 2px 8px; border-radius: 4px; font-size: 12px;">✓ SUCCESS</span>'
            border_color = "#10b981"
        else:
            badge = '<span style="background-color: #ef4444; color: white; padding: 2px 8px; border-radius: 4px; font-size: 12px;">✗ ERROR</span>'
            border_color = "#ef4444"

        html_parts = [f'<div style="border-left: 4px solid {border_color}; padding-left: 12px; margin: 8px 0;">']
        html_parts.append(f'<div style="margin-bottom: 8px;">{badge}</div>')

        # Pending actions (Human-in-the-Loop)
        if self.pending_actions:
            html_parts.append(
                '<div style="background-color: #fef3c7; padding: 12px; border-radius: 6px; margin: 8px 0;">')
            html_parts.append('<strong style="color: #92400e;">🔔 Actions Awaiting Approval:</strong>')

            for i, action in enumerate(self.pending_actions, 1):
                html_parts.append(
                    f'<div style="margin: 8px 0; padding: 8px; background-color: white; border-radius: 4px;">')
                html_parts.append(f'<div><strong>{i}. {action.action_name}</strong></div>')

                # Args
                args_json = json.dumps(action.args, indent=2)
                html_parts.append(f'<div style="margin: 4px 0; font-family: monospace; font-size: 12px;">')
                html_parts.append(
                    f'<strong>Args:</strong><pre style="background-color: #f9fafb; padding: 4px; margin: 4px 0;">{args_json}</pre>')
                html_parts.append('</div>')

                # Allowed decisions
                decision_badges = ' '.join([
                    f'<span style="background-color: #e0e7ff; color: #3730a3; padding: 2px 6px; border-radius: 3px; font-size: 11px;">{d}</span>'
                    for d in action.allowed_decisions
                ])
                html_parts.append(f'<div style="margin: 4px 0;"><strong>Allowed:</strong> {decision_badges}</div>')

                if action.description:
                    html_parts.append(
                        f'<div style="margin: 4px 0; color: #6b7280; font-size: 12px;">{action.description}</div>')

                html_parts.append('</div>')

            # Add approval code snippet
            html_parts.append(
                '<details style="margin-top: 8px;"><summary style="cursor: pointer; color: #6366f1;">📝 How to approve/reject</summary>')
            html_parts.append(
                '<pre style="background-color: #f3f4f6; padding: 8px; border-radius: 4px; margin-top: 4px;"><code>')
            html_parts.append('from langgraph.types import Command\n\n')
            html_parts.append('# Approve\n')
            html_parts.append('result = agent.invoke(\n')
            html_parts.append('    Command(resume=["approve"]),\n')
            html_parts.append(f'    config={{"configurable": {{"thread_id": "{self.thread_id}"}}}}\n')
            html_parts.append(')\n\n')
            html_parts.append('# Reject\n')
            html_parts.append('result = agent.invoke(\n')
            html_parts.append('    Command(resume=["reject"]),\n')
            html_parts.append(f'    config={{"configurable": {{"thread_id": "{self.thread_id}"}}}}\n')
            html_parts.append(')')
            html_parts.append('</code></pre></details>')

            html_parts.append('</div>')

        # Answer
        if self.answer:
            html_parts.append(f'<div style="margin: 8px 0; font-size: 14px;">{self.answer}</div>')

        # Structured data
        if self.data:
            json_str = json.dumps(self.data, indent=2)
            html_parts.append(f'<details><summary style="cursor: pointer; color: #6366f1;">📊 Structured Data</summary>')
            html_parts.append(
                f'<pre style="background-color: #f3f4f6; padding: 8px; border-radius: 4px; overflow-x: auto;"><code>{json_str}</code></pre>')
            html_parts.append('</details>')

        # Error message
        if self.error:
            html_parts.append(
                f'<div style="color: #ef4444; margin: 8px 0;">❌ <strong>Error:</strong> {self.error}</div>')

        # Metadata
        meta_parts = []
        if self.confidence is not None:
            meta_parts.append(f'Confidence: {self.confidence:.1%}')
        if self.sources:
            sources_html = '<br>'.join([f'• <a href="{s}" target="_blank">{s}</a>' for s in self.sources])
            meta_parts.append(f'Sources:<br>{sources_html}')
        if self.thread_id:
            meta_parts.append(f'Thread: <code>{self.thread_id}</code>')

        if meta_parts:
            html_parts.append(
                f'<div style="margin-top: 8px; padding-top: 8px; border-top: 1px solid #e5e7eb; font-size: 12px; color: #6b7280;">')
            html_parts.append('<br>'.join(meta_parts))
            html_parts.append('</div>')

        html_parts.append('</div>')
        return ''.join(html_parts)

    def pretty_print(self):
        """Alternative: Pretty print with colors (requires rich library if installed)"""
        try:
            from rich.console import Console
            from rich.panel import Panel
            from rich.syntax import Syntax

            console = Console()

            # Build content
            content_parts = []

            if self.pending_actions:
                content_parts.append("[yellow]🔔 Actions Awaiting Approval:[/yellow]")
                for i, action in enumerate(self.pending_actions, 1):
                    content_parts.append(f"\n{i}. [bold]{action.action_name}[/bold]")
                    content_parts.append(f"   Allowed: {', '.join(action.allowed_decisions)}")

            if self.answer:
                content_parts.append(self.answer)

            if self.data:
                json_str = json.dumps(self.data, indent=2)
                syntax = Syntax(json_str, "json", theme="monokai", line_numbers=False)
                content_parts.append(syntax)

            if self.error:
                content_parts.append(f"[red]❌ Error: {self.error}[/red]")

            # Metadata
            meta = []
            if self.confidence is not None:
                meta.append(f"Confidence: {self.confidence:.1%}")
            if self.sources:
                meta.append(f"Sources: {len(self.sources)}")

            # Title based on status
            if self.status == "pending_approval":
                title = "[yellow]⏸ PENDING APPROVAL[/yellow]"
                border_style = "yellow"
            elif self.success:
                title = "[green]✓ SUCCESS[/green]"
                border_style = "green"
            else:
                title = "[red]✗ ERROR[/red]"
                border_style = "red"

            subtitle = " | ".join(meta) if meta else None

            console.print(Panel(
                "\n\n".join(str(p) for p in content_parts),
                title=title,
                subtitle=subtitle,
                border_style=border_style
            ))

        except ImportError:
            # Fallback to __repr__ if rich is not installed
            print(self)


# ============================================================================
# HELPER: Convert LangGraph state to AgentResponse
# ============================================================================

def state_to_response(state, thread_id: Optional[str] = None) -> AgentResponse:
    """
    Convert LangGraph StateSnapshot to AgentResponse

    Handles:
    - Complete responses
    - Pending approvals (interrupts/HITL)
    - Errors

    Usage:
        state = agent.get_state(config)
        response = state_to_response(state, thread_id)
        response  # Display in Jupyter
    """
    # Check for interrupts (HITL)
    if state.tasks and any(task.interrupts for task in state.tasks):
        pending_actions = []

        for task in state.tasks:
            if task.interrupts:
                for interrupt in task.interrupts:
                    interrupt_value = interrupt.value

                    # Extract action requests
                    if 'action_requests' in interrupt_value:
                        for action_req in interrupt_value['action_requests']:
                            # Find allowed decisions for this action
                            allowed = ['approve', 'reject']  # default
                            if 'review_configs' in interrupt_value:
                                for config in interrupt_value['review_configs']:
                                    if config.get('action_name') == action_req['name']:
                                        allowed = config.get('allowed_decisions', allowed)

                            pending_actions.append(PendingAction(
                                action_name=action_req['name'],
                                args=action_req.get('args', {}),
                                description=action_req.get('description'),
                                allowed_decisions=allowed,
                                interrupt_id=interrupt.id
                            ))

        return AgentResponse(
            status="pending_approval",
            answer="Action requires your approval before execution.",
            pending_actions=pending_actions,
            success=True,
            thread_id=thread_id or state.config['configurable'].get('thread_id'),
            checkpoint_id=state.config['configurable'].get('checkpoint_id')
        )

    # Check for errors
    if state.tasks and any(task.error for task in state.tasks):
        error_messages = [task.error for task in state.tasks if task.error]
        return AgentResponse(
            status="error",
            success=False,
            error="; ".join(error_messages),
            thread_id=thread_id or state.config['configurable'].get('thread_id')
        )

    # Extract the last AI message
    messages = state.values.get('messages', [])
    last_message = messages[-1] if messages else None

    if last_message and hasattr(last_message, 'content'):
        return AgentResponse(
            status="complete",
            answer=last_message.content,
            success=True,
            thread_id=thread_id or state.config['configurable'].get('thread_id'),
            checkpoint_id=state.config['configurable'].get('checkpoint_id')
        )

    return AgentResponse(
        status="complete",
        answer="No response generated.",
        success=True,
        thread_id=thread_id or state.config['configurable'].get('thread_id')
    )


def result_to_response(result: Dict[str, Any], thread_id: Optional[str] = None) -> AgentResponse:
    """
    Convert a plain result dict (as returned by agent.invoke/graph.stream)
    into AgentResponse. Supports LangGraph interrupts under "__interrupt__".

    Expected shapes (examples):
      {
        "messages": [HumanMessage(...), AIMessage(...)],
        "__interrupt__": [Interrupt(value={"action_requests": [...], "review_configs": [...]}, id=...)]
      }
    """
    # Handle interrupts (HITL)
    interrupts = result.get("__interrupt__")
    if interrupts:
        pending_actions: List[PendingAction] = []

        for intr in interrupts:
            # Interrupt can be an object with attributes or a dict
            intr_value = getattr(intr, "value", None) or intr.get("value") if isinstance(intr, dict) else None
            intr_id = getattr(intr, "id", None) or intr.get("id") if isinstance(intr, dict) else None
            if not intr_value:
                continue

            action_reqs = intr_value.get("action_requests", [])
            review_cfgs = intr_value.get("review_configs", [])

            # index allowed decisions by action name
            allowed_by_action: Dict[str, List[str]] = {}
            for cfg in review_cfgs:
                name = cfg.get("action_name")
                if name:
                    allowed_by_action[name] = cfg.get("allowed_decisions", ["approve", "reject"])

            for req in action_reqs:
                name = req.get("name") or req.get("action_name") or "action"
                args = req.get("args", {})
                desc = req.get("description")
                allowed = allowed_by_action.get(name, ["approve", "reject"])
                pending_actions.append(
                    PendingAction(
                        action_name=name,
                        args=args,
                        description=desc,
                        allowed_decisions=allowed,
                        interrupt_id=intr_id,
                    )
                )

        return AgentResponse(
            status="pending_approval",
            answer="Action requires your approval before execution.",
            pending_actions=pending_actions or None,
            success=True,
            thread_id=thread_id,
        )

    # Extract last AI message content if available
    messages = result.get("messages", [])
    last_content: Optional[str] = None
    if messages:
        last = messages[-1]
        last_content = getattr(last, "content", None)
        if last_content is None and isinstance(last, dict):
            last_content = last.get("content")

    if last_content:
        return AgentResponse(status="complete", answer=last_content, success=True, thread_id=thread_id)

    # Error fallback
    err = result.get("error") or result.get("message")
    if err:
        return AgentResponse(status="error", success=False, error=str(err), thread_id=thread_id)

    return AgentResponse(status="complete", answer="", success=True, thread_id=thread_id)