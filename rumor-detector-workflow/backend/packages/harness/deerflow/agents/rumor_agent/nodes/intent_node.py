"""Intent recognition node (stub for demo)."""

import logging

from deerflow.agents.rumor_agent.state import RumorState, extract_user_text

logger = logging.getLogger(__name__)


def intent_node(state: RumorState) -> dict:
    """Stub: always returns rumor_detect regardless of input."""
    user_msg = extract_user_text(state)
    logger.info("intent_node (stub): input=%r -> rumor_detect", user_msg[:80])
    return {"intent": "rumor_detect"}
