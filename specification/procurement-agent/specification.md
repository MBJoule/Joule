# Specification: procurement-agent

> **Guidelines**: Read all applicable guidelines before executing ANY tasks below:
> - [guidelines.md](../guidelines.md) — Universal execution rules
> - [guidelines-agent.md](../guidelines-agent.md) — Universal agent patterns
> - [guidelines-agent-python.md](../guidelines-agent-python.md) — Python implementation details
> - [guidelines-agent-skills.md](../guidelines-agent-skills.md) — Runtime skills patterns
> - [guidelines-agent-mcp.md](../guidelines-agent-mcp.md) — MCP integration patterns

---

## Basic Setup

- [x] Read `product-requirements-document.md` and `intent.md` to load full context before starting
- [x] Bootstrap agent code in `assets/procurement-agent/` using the `sap-agent-bootstrap` instructions (invoke from inside `assets/procurement-agent/`, use copy commands — do NOT create files manually)
- [x] Install dependencies, validate the agent starts and responds at `/.well-known/agent.json`

---

## Runtime Skills

> Read [guidelines-agent-skills.md](../guidelines-agent-skills.md) before deciding.

The procurement agent has a multi-step contract recommendation flow with domain-specific ranking logic. Create the following runtime skill:

- [x] Create `assets/procurement-agent/app/skills/contract-recommendation/SKILL.md` with:
  - YAML frontmatter: `name: contract-recommendation`, `description: Guides the agent through contract search, ranking, and purchase requisition creation for a material request`
  - Body: Step-by-step instructions covering:
    1. Parse the user's natural-language material description; ask one clarifying question if the material cannot be identified
    2. Query S/4HANA for active purchasing contracts matching the material using the Purchase Contracts MCP tool (page size max 100)
    3. If no contracts found, inform the user and stop — do not proceed to requisition creation
    4. Retrieve pricing and supplier conditions from Purchasing Info Records MCP tool for each matching contract
    5. Rank contracts: primary sort by lowest price (net price from info record), secondary sort by preferred supplier (supplier flag on contract); present top 3 with rationale
    6. Present the recommendation in a clear summary: supplier name, contracted price, info record price, ranking reason; ask the user to confirm or select a different contract
    7. Only after explicit user confirmation, call the Purchase Requisition MCP tool to create the requisition referencing the confirmed contract
    8. Return the requisition number and contract reference in the confirmation message
    9. Guardrails: never create a requisition without user confirmation; never reference an expired or inactive contract; relay all MCP tool errors verbatim

---

## Project-Specific Tasks

### Agent Identity & System Prompt

- [x] Open `assets/procurement-agent/app/agent.py` and update the `@prompt_section` / `get_system_prompt` body with:
  - Agent purpose: "You are a Procurement Agent. You help buyers and requestors find the best purchasing contract for their material needs and create a purchase requisition referencing that contract — all from a plain-language description."
  - Instruction to never fabricate contract data or requisition numbers: "IMPORTANT: You MUST use tools to retrieve live data from SAP S/4HANA. Never fabricate, guess, or invent contract numbers, prices, supplier names, or requisition numbers."
  - Instruction to always use the `contract-recommendation` runtime skill for any material request
  - Instruction to never create a purchase requisition without explicit user confirmation in the same conversation turn
  - Instruction to set page size to max 100 on all tool calls that accept a pagination parameter
  - Instruction to relay MCP tool errors verbatim without adding suggestions
  - Instruction for confirmation gate: "Before calling any tool that creates a document in S/4HANA, explicitly ask the user to confirm the action and wait for their response."

### Contract Search & Retrieval (REQ-01, REQ-02)

- [x] The agent must accept a free-text material description from the user via SAP Joule
- [x] The agent must invoke the Purchase Contracts MCP tool to search for active contracts matching the described material
  - Filter: only active contracts (`PurchaseContractStatus = active`)
  - Return: contract number, supplier name, material description, validity dates, net price
- [x] If the user's description is ambiguous (material cannot be matched), the agent must ask exactly one targeted clarifying question before querying
- [x] If no active contract is found, the agent must clearly inform the user and stop — no requisition creation

### Contract Recommendation with Rationale (REQ-03)

- [x] The agent must invoke the Purchasing Info Records MCP tool to retrieve current pricing and supplier conditions for each matching contract
- [x] The agent must rank contracts using the following logic (custom, inside the runtime skill):
  1. Primary sort: lowest net price (from info record)
  2. Secondary sort: preferred supplier flag (from contract)
- [x] The agent must present up to 3 ranked contracts with the following details per contract:
  - Supplier name
  - Contracted price (from contract)
  - Info record price (current)
  - Ranking reason (e.g. "Lowest price", "Preferred supplier")
- [x] The agent must ask the user to confirm the recommended contract or select an alternative before proceeding

### Purchase Requisition Creation (REQ-04, REQ-05)

- [x] The agent must only invoke the Purchase Requisition MCP tool **after** receiving explicit user confirmation in the same conversation turn
- [x] The Purchase Requisition MCP tool call must include:
  - Material description (from user input)
  - Contract reference number (the confirmed contract)
  - Quantity and unit of measure (request from user if not provided)
  - Purchasing organisation (derive from contract if available)
- [x] On successful creation, the agent must return:
  - Purchase requisition number
  - Referenced contract number
  - Short confirmation summary
- [x] On failure (MCP tool returns an error), the agent must relay the error verbatim and stop — do not retry silently

### Pricing Enrichment (REQ-06 — High-Want)

- [x] Display both the contracted price and the current info record price side-by-side in the recommendation so the user can compare
- [x] If the info record call fails for a specific contract, omit the info record price for that row and proceed — do not block the entire recommendation

### Guardrails

- [x] The agent must never reference an expired or inactive contract (validate validity dates before presenting)
- [x] The agent must never modify or delete existing contracts or requisitions
- [x] If the user asks the agent to skip the confirmation step, the agent must decline and explain why

---

## Business Instrumentation

- [x] Add instrumentation for each PRD milestone using `instrumentation.log_milestone` and a named OpenTelemetry span around its business operation:
  - `M1` — `material_need_captured`: span around natural-language intake parsing; log `M1.achieved: material need captured from user input` / `M1.missed: material description could not be parsed or was not provided`
  - `M2` — `contracts_retrieved`: span around Purchase Contracts MCP tool call; log `M2.achieved: matching contracts retrieved from S/4HANA` / `M2.missed: no matching contracts found or S/4HANA query failed`
  - `M3` — `best_contract_recommended`: span around ranking logic and user presentation; log `M3.achieved: contract recommendation presented to user` / `M3.missed: contract ranking or recommendation presentation failed`
  - `M4` — `purchase_requisition_created`: span around Purchase Requisition MCP tool call; log `M4.achieved: purchase requisition created in S/4HANA` / `M4.missed: purchase requisition creation failed or was not confirmed by user`
  - `M5` — `confirmation_delivered`: span around confirmation message delivery; log `M5.achieved: confirmation with requisition and contract reference delivered to user` / `M5.missed: confirmation message was not delivered`
- [x] Verify `bootstrap(app)` is called after `app = server.build()` in `main.py`

---

## MCP Tool Integration

> Read [guidelines-agent-mcp.md](../guidelines-agent-mcp.md) for complete MCP integration patterns.
> This asset uses **Path A** — API spec files exist in `api-specs/`; no pre-built MCP servers were found.

### API Specs available

| API | ORD ID | Spec file | MCP tool scope | Resources in scope |
|-----|--------|-----------|----------------|--------------------|
| Purchase Contracts | `sap.s4:apiResource:API_PURCHASECONTRACT_PROCESS_SRV_0002:v1` | `api-specs/API_PURCHASECONTRACT_PROCESS_SRV_0002.edmx` | read-only | PurchaseContract, PurchaseContractItem |
| Purchase Requisition | `sap.s4:apiResource:CE_PURCHASEREQUISITION_0001:v1` | `api-specs/CE_PURCHASEREQUISITION_0001.edmx` | read-write | PurchaseRequisition, PurchaseRequisitionItem |
| Purchasing Info Records | `sap.s4:apiResource:API_INFORECORD_PROCESS_SRV:v1` | `api-specs/API_INFORECORD_PROCESS_SRV.edmx` | read-only | PurchasingInfoRecord, PurchasingInfoRecordValidity |

```
MCP API: sap.s4:apiResource:API_PURCHASECONTRACT_PROCESS_SRV_0002:v1
MCP tool scope: read-only
Resources in scope: PurchaseContract, PurchaseContractItem

MCP API: sap.s4:apiResource:CE_PURCHASEREQUISITION_0001:v1
MCP tool scope: read-write
Resources in scope: PurchaseRequisition, PurchaseRequisitionItem

MCP API: sap.s4:apiResource:API_INFORECORD_PROCESS_SRV:v1
MCP tool scope: read-only
Resources in scope: PurchasingInfoRecord, PurchasingInfoRecordValidity
```

- [x] Invoke `mcp-translation-file` skill for each of the three API specs in `api-specs/`:
  - `api-specs/API_PURCHASECONTRACT_PROCESS_SRV_0002.edmx` → generate translation (read-only scope: PurchaseContract, PurchaseContractItem)
  - `api-specs/CE_PURCHASEREQUISITION_0001.edmx` → generate translation (read-write scope: PurchaseRequisition, PurchaseRequisitionItem)
  - `api-specs/API_INFORECORD_PROCESS_SRV.edmx` → generate translation (read-only scope: PurchasingInfoRecord, PurchasingInfoRecordValidity)
- [x] Invoke `setup-solution` skill to create and register one MCP server asset per generated translation
- [x] Verify the template `AgentExecutor` loads tools via `mcp_providers.agw.get_mcp_tools()` and passes them to `SampleAgent.stream()` — do not add a second MCP loader; do not import `sap_cloud_sdk.agentgateway` directly
- [x] Read the generated `asset.yaml` for each MCP server asset and copy the exact `ordId` value into the agent's `asset.yaml` under `requires` — one entry per MCP server. Do not invent or infer ORD IDs.
- [x] After `mcp-translation-file` and `setup-solution` complete, generate `mcp-mock.json` using the `mcp-mock-config` skill

---

## Testing

> See [guidelines-agent-python.md](../guidelines-agent-python.md) for Python testing setup and patterns.

- [x] `conftest.py` sets only `IBD_TESTING=true`
- [x] Write one integration test covering the full happy-path flow:
  - Input: user message describing a material need (e.g. "I need 50 units of industrial bolts M8")
  - Mocked LLM: returns tool calls in sequence (search contracts → get info records → present recommendation → user confirms → create requisition)
  - Mocked MCP: returns sample contracts, info records, and a requisition creation response
  - Assert: final agent response contains a requisition number and contract reference
- [x] Write one test for the guardrail: agent does not call the requisition creation tool when user has not confirmed
- [x] Write one test for the no-contract scenario: agent stops and informs the user when contract search returns empty
- [x] Run `pytest` from `assets/procurement-agent/` (no args) — if coverage < 70%, add tests until threshold met
- [x] Run `pytest` again from `assets/procurement-agent/` (no args) to generate final `test_report.json`
- [x] Verify `test_report.json` exists in `assets/procurement-agent/`
