"""
LangGraph Workflow
==================
Defines the sequential agent graph:
  START → parse_mapping → sql_agent → json_agent → dag_agent → END

All agents communicate via the shared GraphState.
"""
from langgraph.graph import StateGraph, START, END

from state import GraphState
from parser.mapping_parser import parse_mapping_node
from agents.sql_agent import sql_agent_node
from agents.json_agent import json_agent_node
from agents.dag_agent import dag_agent_node


def build_graph():
    """Build and compile the LangGraph workflow."""

    workflow = StateGraph(GraphState)

    # ── Add nodes ──────────────────────────────────────────────────────────
    workflow.add_node("parse_mapping", parse_mapping_node)
    workflow.add_node("sql_agent", sql_agent_node)
    workflow.add_node("json_agent", json_agent_node)
    workflow.add_node("dag_agent", dag_agent_node)

    # ── Define sequential edges ────────────────────────────────────────────
    workflow.add_edge(START, "parse_mapping")
    workflow.add_edge("parse_mapping", "sql_agent")
    workflow.add_edge("sql_agent", "json_agent")
    workflow.add_edge("json_agent", "dag_agent")
    workflow.add_edge("dag_agent", END)

    # ── Compile ────────────────────────────────────────────────────────────
    app = workflow.compile()
    return app
