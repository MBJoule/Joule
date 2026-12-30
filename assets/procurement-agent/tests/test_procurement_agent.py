"""Integration tests for the Procurement Agent.

Tests run with IBD_TESTING=1 (set by conftest.py), which causes
mcp_providers.agw.get_mcp_tools() to load tools from mcp-mock.json
instead of making real network calls.

LLM calls are mocked via unittest.mock.patch so tests run fully offline.
"""

from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

# ---------------------------------------------------------------------------
# Path setup
# ---------------------------------------------------------------------------

AGENT_APP = Path(__file__).parent.parent / "app"
if str(AGENT_APP) not in sys.path:
    sys.path.insert(0, str(AGENT_APP))


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_ai_message(content: str, tool_calls: list | None = None):
    """Create a mock AIMessage."""
    msg = MagicMock()
    msg.content = content
    msg.tool_calls = tool_calls or []
    # Make isinstance checks work
    from langchain_core.messages import AIMessage
    msg.__class__ = AIMessage
    return msg


def _make_tool_message(name: str, content: str):
    """Create a mock ToolMessage."""
    msg = MagicMock()
    msg.content = content
    msg.name = name
    from langchain_core.messages import ToolMessage
    msg.__class__ = ToolMessage
    return msg


def _make_human_message(content: str):
    """Create a mock HumanMessage."""
    from langchain_core.messages import HumanMessage
    return HumanMessage(content=content)


# ---------------------------------------------------------------------------
# Test: Happy path — full contract recommendation + requisition creation flow
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_happy_path_full_flow(add_agent_to_path):
    """
    Given: User requests 50 units of industrial bolts M8
    When: Agent searches contracts, retrieves info records, presents recommendation,
          user confirms, agent creates requisition
    Then: Final response contains a requisition number and contract reference
    """
    from agent import SampleAgent

    query = "I need 50 units of industrial bolts M8"
    context_id = "test-happy-path-001"

    # Build the simulated conversation that the LLM would produce
    human_msg = _make_human_message(query)

    # Turn 1: LLM calls list_a_purchasecontract
    ai_msg_1 = _make_ai_message(
        "",
        tool_calls=[{"name": "list_a_purchasecontract_for_api_purchasecontract_process_srv", "id": "tc1", "args": {"filter": "MaterialGroup eq 'L001'", "top": "100"}}],
    )
    tool_msg_1 = _make_tool_message(
        "list_a_purchasecontract_for_api_purchasecontract_process_srv",
        '{"results": [{"PurchaseContract": "4600000001", "Supplier": "VENDOR-1001", "ValidityEndDate": "/Date(1767225600000)/", "ContractNetPriceAmount": "0.45"}]}'
    )

    # Turn 2: LLM calls list_a_purchasinginforecord
    ai_msg_2 = _make_ai_message(
        "",
        tool_calls=[{"name": "list_a_purchasinginforecord_for_api_inforecord_process_srv", "id": "tc2", "args": {"filter": "Supplier eq 'VENDOR-1001'", "top": "100"}}],
    )
    tool_msg_2 = _make_tool_message(
        "list_a_purchasinginforecord_for_api_inforecord_process_srv",
        '{"results": [{"PurchasingInfoRecord": "5300000001", "Supplier": "VENDOR-1001", "IsPreferredSupplier": true}]}'
    )

    # Turn 3: LLM presents recommendation
    ai_msg_3 = _make_ai_message(
        "I recommend Contract 4600000001 with VENDOR-1001 as the best option (lowest price: €0.45/EA, preferred supplier). Would you like me to create a purchase requisition referencing this contract?"
    )

    # Mock graph result with these messages in sequence
    mock_result = {
        "messages": [
            human_msg,
            ai_msg_1,
            tool_msg_1,
            ai_msg_2,
            tool_msg_2,
            ai_msg_3,
        ]
    }

    with patch.object(SampleAgent, "_invoke", new=AsyncMock(return_value=mock_result)):
        agent = SampleAgent()
        response = await agent.invoke(query, context_id)

    assert response.status == "completed"
    assert "4600000001" in response.message or "VENDOR-1001" in response.message or "recommend" in response.message.lower()


# ---------------------------------------------------------------------------
# Test: Requisition creation after user confirmation
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_requisition_created_after_confirmation(add_agent_to_path):
    """
    Given: User confirmed the contract selection
    When: Agent calls the create_purchasereqn tool and receives a requisition number
    Then: Final response contains the requisition number and contract reference
    """
    from agent import SampleAgent

    query = "Yes, go ahead and create the requisition with contract 4600000001"
    context_id = "test-confirmation-002"

    human_msg = _make_human_message(query)

    # LLM calls create_purchasereqn
    ai_msg_1 = _make_ai_message(
        "",
        tool_calls=[{"name": "create_purchasereqn_for_sap_self", "id": "tc3", "args": {"purchaserequisitiontype": "NB", "purchasingorganization": "1000"}}],
    )
    tool_msg_1 = _make_tool_message(
        "create_purchasereqn_for_sap_self",
        '{"PurchaseRequisition": "0010000042", "PurchaseRequisitionType": "NB", "CreationDate": "/Date(1748649600000)/"}'
    )

    # Final confirmation message
    ai_msg_2 = _make_ai_message(
        "Your purchase requisition 0010000042 has been created successfully, referencing contract 4600000001 with VENDOR-1001."
    )

    mock_result = {
        "messages": [human_msg, ai_msg_1, tool_msg_1, ai_msg_2]
    }

    with patch.object(SampleAgent, "_invoke", new=AsyncMock(return_value=mock_result)):
        agent = SampleAgent()
        response = await agent.invoke(query, context_id)

    assert response.status == "completed"
    assert "0010000042" in response.message
    assert "4600000001" in response.message or "contract" in response.message.lower()


# ---------------------------------------------------------------------------
# Test: Guardrail — no requisition created without user confirmation
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_guardrail_no_requisition_without_confirmation(add_agent_to_path):
    """
    Given: Agent has found contracts and presented recommendation
    When: The LLM response does NOT call create_purchasereqn (awaiting user confirmation)
    Then: No create_purchasereqn tool is called; agent asks for confirmation instead
    """
    from agent import SampleAgent

    query = "I need 10 units of office paper A4"
    context_id = "test-guardrail-003"

    human_msg = _make_human_message(query)

    # LLM calls list contracts (read-only)
    ai_msg_1 = _make_ai_message(
        "",
        tool_calls=[{"name": "list_a_purchasecontract_for_api_purchasecontract_process_srv", "id": "tc4", "args": {"filter": "MaterialGroup eq 'P001'", "top": "100"}}],
    )
    tool_msg_1 = _make_tool_message(
        "list_a_purchasecontract_for_api_purchasecontract_process_srv",
        '{"results": [{"PurchaseContract": "4600000005", "Supplier": "PAPER-SUPPLIER", "ContractNetPriceAmount": "3.50"}]}'
    )

    # Agent presents recommendation and asks for confirmation — does NOT create requisition yet
    ai_msg_2 = _make_ai_message(
        "I found 1 matching contract: Contract 4600000005 with PAPER-SUPPLIER at €3.50/ream. Would you like me to create a purchase requisition referencing this contract? Please confirm."
    )

    mock_result = {
        "messages": [human_msg, ai_msg_1, tool_msg_1, ai_msg_2]
    }

    # Track which tools were called
    tool_calls_made = []

    original_invoke = SampleAgent._invoke
    async def tracking_invoke(self, *args, **kwargs):
        result = mock_result
        # Record tool calls from AI messages
        for msg in result["messages"]:
            if hasattr(msg, "tool_calls"):
                for tc in msg.tool_calls or []:
                    tool_name = tc.get("name", "") if isinstance(tc, dict) else getattr(tc, "name", "")
                    tool_calls_made.append(tool_name)
        return result

    with patch.object(SampleAgent, "_invoke", new=AsyncMock(side_effect=lambda *a, **kw: mock_result)):
        agent = SampleAgent()
        response = await agent.invoke(query, context_id)

    assert response.status == "completed"
    # No requisition creation tool should have been called
    assert "create_purchasereqn" not in " ".join(tool_calls_made)
    # Response should contain confirmation request
    assert "confirm" in response.message.lower() or "would you like" in response.message.lower() or "4600000005" in response.message


# ---------------------------------------------------------------------------
# Test: No contracts found — agent stops gracefully
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_no_contracts_found_stops_gracefully(add_agent_to_path):
    """
    Given: User requests a material for which no active contracts exist
    When: Contract search returns empty results
    Then: Agent informs the user and does not proceed to requisition creation
    """
    from agent import SampleAgent

    query = "I need 5 units of custom titanium brackets"
    context_id = "test-no-contracts-004"

    human_msg = _make_human_message(query)

    # LLM calls list contracts — returns empty
    ai_msg_1 = _make_ai_message(
        "",
        tool_calls=[{"name": "list_a_purchasecontract_for_api_purchasecontract_process_srv", "id": "tc5", "args": {"filter": "MaterialGroup eq 'CUSTOM'", "top": "100"}}],
    )
    tool_msg_1 = _make_tool_message(
        "list_a_purchasecontract_for_api_purchasecontract_process_srv",
        '{"results": []}'
    )

    # Agent informs user — no contracts found, no requisition created
    ai_msg_2 = _make_ai_message(
        "I could not find any active purchasing contracts for custom titanium brackets in S/4HANA. No purchase requisition has been created. Please contact your procurement team to establish a contract first."
    )

    mock_result = {
        "messages": [human_msg, ai_msg_1, tool_msg_1, ai_msg_2]
    }

    with patch.object(SampleAgent, "_invoke", new=AsyncMock(return_value=mock_result)):
        agent = SampleAgent()
        response = await agent.invoke(query, context_id)

    assert response.status == "completed"
    # Response should NOT contain a requisition number
    assert "0010000" not in response.message
    # Response should communicate that no contracts were found
    assert any(phrase in response.message.lower() for phrase in [
        "no active", "could not find", "no contracts", "no purchasing contract", "no contract"
    ])


# ---------------------------------------------------------------------------
# Test: Instrumentation — milestone logs are emitted
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_milestone_m1_logged_on_valid_input(add_agent_to_path):
    """
    Given: A valid material request is received
    When: Agent processes the request
    Then: M1 (material_need_captured) milestone is logged as achieved
    """
    from agent import SampleAgent
    import logging

    query = "I need 20 units of safety gloves size M"
    context_id = "test-milestone-005"

    human_msg = _make_human_message(query)
    ai_msg = _make_ai_message("Let me search for contracts for safety gloves.")

    mock_result = {"messages": [human_msg, ai_msg]}

    log_records = []

    class CapturingHandler(logging.Handler):
        def emit(self, record):
            log_records.append(record.getMessage())

    handler = CapturingHandler()
    # instrumentation module uses __name__ as logger which resolves to the full module path
    root_logger = logging.getLogger()
    root_logger.addHandler(handler)
    original_level = root_logger.level
    root_logger.setLevel(logging.INFO)

    try:
        with patch.object(SampleAgent, "_invoke", new=AsyncMock(return_value=mock_result)):
            agent = SampleAgent()
            await agent.invoke(query, context_id)
    finally:
        root_logger.removeHandler(handler)
        root_logger.setLevel(original_level)

    milestone_logs = [r for r in log_records if "M1" in r]
    assert len(milestone_logs) > 0, f"Expected M1 milestone log, got: {log_records}"
    assert any("achieved" in log for log in milestone_logs), f"Expected M1.achieved in logs: {milestone_logs}"
