"""State definition for the Rumor Detection agent."""

from typing import NotRequired

from langchain.agents import AgentState


class RumorState(AgentState):
    intent: NotRequired[str | None]
    rumor_category: NotRequired[str | None]
    gathered_evidence: NotRequired[str | None]


def extract_user_text(state: RumorState) -> str:
    """Extract plain text from the last human message.

    The frontend may send content as a plain string or as a list of
    content blocks like [{"type": "text", "text": "..."}].
    This helper normalises both formats into a single string.
    """
    for msg in reversed(state.get("messages", [])):
        if not (hasattr(msg, "type") and msg.type == "human"):
            continue
        content = msg.content
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            parts = []
            for block in content:
                if isinstance(block, str):
                    parts.append(block)
                elif isinstance(block, dict) and block.get("type") == "text":
                    parts.append(block.get("text", ""))
            return "".join(parts)
        return str(content)
    return ""
