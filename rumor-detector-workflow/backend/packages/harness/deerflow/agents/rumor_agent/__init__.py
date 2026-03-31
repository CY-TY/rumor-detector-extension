"""Rumor Detection agent — registered as a LangGraph graph."""

from langchain_core.runnables import RunnableConfig

from .graph import build_rumor_graph


def make_rumor_agent(config: RunnableConfig):
    """Factory function referenced by langgraph.json."""
    return build_rumor_graph()
