"""StateGraph definition for the Rumor Detection demo pipeline.

Demo flow (linear, no branching):
    intent (stub) -> classify (stub) -> common_sense -> judge -> END
"""

from langgraph.graph import END, StateGraph

from .nodes import classify_node, common_sense_node, intent_node, judge_node
from .state import RumorState


def build_rumor_graph():
    graph = StateGraph(RumorState)

    graph.add_node("intent", intent_node)
    graph.add_node("classify", classify_node)
    graph.add_node("common_sense", common_sense_node)
    graph.add_node("judge", judge_node)

    graph.set_entry_point("intent")
    graph.add_edge("intent", "classify")
    graph.add_edge("classify", "common_sense")
    graph.add_edge("common_sense", "judge")
    graph.add_edge("judge", END)

    return graph.compile()
