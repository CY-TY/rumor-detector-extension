"""Rumor classification node (stub for demo)."""

import logging

from deerflow.agents.rumor_agent.state import RumorState

logger = logging.getLogger(__name__)


def classify_node(state: RumorState) -> dict:
    """Stub: always returns common_sense regardless of input."""
    logger.info("classify_node (stub): -> common_sense")
    return {"rumor_category": "common_sense"}
