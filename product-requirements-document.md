# Product Requirements Document (PRD)

**Title:** Procurement Agent — Natural-Language Material Requests  
**Date:** 2026-12-30  
**Owner:** Procurement Product Owner  
**Solution Category:** AI Agent

---

## Product Purpose & Value Proposition

**Elevator Pitch:**  
Buyers and requestors today must manually search through purchasing contracts in SAP S/4HANA before raising a material request — a slow, error-prone process that leads to wrong contract selections and maverick spending. This AI agent lets any user describe what they need in plain language, finds the right contract automatically, and creates the purchase requisition without leaving SAP Joule.

**Business Need:**  
There is no guided, intelligent path today between a material need and the correct purchasing contract. Users rely on tribal knowledge or manual lookups, resulting in wrong contract references, delayed approvals, and compliance risk. The agent closes this gap by combining natural-language understanding with direct S/4HANA integration.

**Expected Value:**  
- Eliminate wrong contract selections on purchase requisitions (target: 0%)  
- Reduce the time and effort required to raise a compliant purchase requisition  
- Improve spend compliance by ensuring all requisitions reference valid, active contracts

**Product Objectives (Prioritized):**  
1. Eliminate incorrect contract references on purchase requisitions through intelligent contract matching  
2. Enable any buyer or requestor to initiate a compliant material request in natural language via SAP Joule  
3. Provide a transparent contract recommendation with clear rationale (price, supplier preference) before the requisition is created

---

## Business Metrics

| Metric | Baseline | Target | Timeline | Process / Capability | Source |
|--------|----------|--------|----------|----------------------|--------|
| Wrong contract selections on purchase requisitions | — | 0% (zero wrong contract selections) | — | Contract-driven Purchase Requisition | user |

---

## User Profiles & Personas

### Primary Persona: Marco — Procurement Specialist (Buyer)

Marco is a 35-year-old buyer responsible for managing and fulfilling purchase requisitions across multiple material categories. He works daily in SAP S/4HANA and spends a significant portion of his time verifying that requisitions reference the correct contracts before forwarding them for approval. When a requisition arrives with the wrong contract, he has to reject it, explain the error, and wait for a resubmission — a cycle that slows down the entire procurement process. He is comfortable with SAP and understands contract structures but wants tools that reduce repetitive validation work.

### Secondary Persona: Leila — Internal Requestor (Business User)

Leila is a 28-year-old operations team member who raises material requests on behalf of her department. She has limited procurement knowledge and is not familiar with the contract landscape in SAP. When she needs to request materials, she often guesses which contract to reference or asks a colleague, which leads to delays and frequent rejections. She accesses SAP Joule as an embedded assistant and expects a conversational experience that guides her to the right outcome without requiring deep procurement expertise.

---

## User Goals & Tasks

### For Marco (Procurement Specialist):

**Goals:**
- Reduce time spent correcting requisitions with wrong contract references
- Ensure all requisitions in his queue are contract-compliant before approval

**Key Tasks:**
- Review the agent's contract recommendation and confirm or override it
- Monitor that created requisitions carry the correct contract reference

### For Leila (Internal Requestor):

**Goals:**
- Request materials quickly without needing to understand the contract landscape
- Receive confirmation that the requisition was created correctly

**Key Tasks:**
- Describe a material need in plain language via SAP Joule
- Review the recommended contract and approve the requisition creation

---

## Product Principles

1. **Contract compliance by default:** Every purchase requisition created by the agent must reference a valid, active purchasing contract — no exceptions.
2. **Transparency before action:** The agent always presents its contract recommendation with clear rationale before creating any document in S/4HANA.
3. **Human in the loop for creation:** The agent proposes; the user confirms. The requisition is only created after explicit user approval.
4. **Plain language first:** Users should never need to know contract numbers, material codes, or SAP terminology to get a result.
5. **Fail safe over fail silent:** If no suitable contract is found, the agent clearly communicates this and does not proceed with document creation.

---

## Business Context

**Current State:**  
Buyers and requestors manually search for purchasing contracts in SAP S/4HANA before creating a purchase requisition. This process depends on individual knowledge of the contract portfolio, is time-consuming, and frequently produces errors — particularly for occasional users (requestors) who lack procurement expertise.

**Strategic Alignment:**  
Reducing maverick spend and improving procurement compliance are core objectives in the Source to Pay process. This agent directly supports both by removing the manual, error-prone contract selection step.

**Success Criteria:**  
See Business Metrics section.

---

## Goals and Non-Goals

### Goals (In Scope)

- Accept a natural-language description of a material need from a buyer or requestor via SAP Joule
- Query SAP S/4HANA Cloud Public Edition for active purchasing contracts matching the described need
- Rank matching contracts by price and supplier preference and present a recommendation with rationale
- Create a purchase requisition in S/4HANA referencing the selected contract, upon user confirmation
- Return a confirmation to the user with the requisition number and contract reference

### Non-Goals (Out of Scope)

- Creating or modifying purchasing contracts in S/4HANA
- Creating purchase orders directly (the agent stops at purchase requisition)
- Approving purchase requisitions (approval workflow remains in existing S/4HANA processes)
- Integrating with SAP Ariba or external procurement networks
- Supporting multi-step approval or negotiation workflows

---

## Requirements

### Must-Have Requirements

**REQ-01**: Natural-Language Material Request Intake

- **Problem to Solve:** Users cannot describe what they need in plain language today — they must navigate SAP screens and know contract numbers.
- **User Story:** As a requestor or buyer, I need to describe my material need in plain language via SAP Joule so that I can initiate a compliant purchase requisition without procurement expertise.
- **Acceptance Criteria:**
  - Given I am in SAP Joule, when I describe a material need in free text, then the agent acknowledges my request and begins the contract search.
  - Given I provide an ambiguous description, when the agent cannot determine the material clearly, then it asks a targeted clarifying question before proceeding.
- **Maps to Objective:** Objective 2
- **Priority Rank:** 1

**REQ-02**: Purchasing Contract Search and Retrieval

- **Problem to Solve:** Finding the right contract manually in S/4HANA is slow and error-prone, especially for occasional users.
- **User Story:** As a buyer or requestor, I need the agent to search and retrieve relevant active purchasing contracts from S/4HANA based on my described need so that I do not have to look them up manually.
- **Acceptance Criteria:**
  - Given a material description, when the agent queries S/4HANA, then it returns only active purchasing contracts relevant to that material.
  - Given no matching contract exists, when the agent completes its search, then it informs the user that no contract was found and does not proceed.
- **Maps to Objective:** Objective 1
- **Priority Rank:** 2

**REQ-03**: Contract Recommendation with Rationale

- **Problem to Solve:** When multiple contracts exist, users do not know which one to choose or why.
- **User Story:** As a buyer or requestor, I need the agent to recommend the best contract and explain why so that I can make an informed decision before confirming.
- **Acceptance Criteria:**
  - Given multiple matching contracts, when the agent presents its recommendation, then it includes at minimum the supplier name, contracted price, and the reason for selection (e.g., lowest price, preferred supplier).
  - Given I disagree with the recommendation, when I select a different contract, then the agent accepts my choice and proceeds with it.
- **Maps to Objective:** Objective 3
- **Priority Rank:** 3

**REQ-04**: Purchase Requisition Creation

- **Problem to Solve:** After identifying the right contract, users still need to manually create the requisition in SAP — another step prone to error.
- **User Story:** As a buyer or requestor, I need the agent to create the purchase requisition in S/4HANA referencing the confirmed contract so that I save time and avoid manual entry errors.
- **Acceptance Criteria:**
  - Given I confirm the recommended (or manually selected) contract, when the agent creates the requisition, then the requisition is created in S/4HANA with the correct contract reference.
  - Given the requisition is created successfully, when the agent confirms, then I receive the requisition number and the referenced contract number.
  - Given the creation fails, when S/4HANA returns an error, then the agent communicates the failure clearly and does not retry silently.
- **Maps to Objective:** Objective 1
- **Priority Rank:** 4

**REQ-05**: User Confirmation Gate Before Document Creation

- **Problem to Solve:** Autonomous document creation without user review increases the risk of incorrect data being written to S/4HANA.
- **User Story:** As a buyer or requestor, I need to review and confirm the contract selection before the agent creates any document so that I remain in control of what is submitted.
- **Acceptance Criteria:**
  - Given a contract recommendation is presented, when I have not yet confirmed, then no document is created in S/4HANA.
  - Given I confirm the selection, when the agent proceeds, then the requisition is created exactly as presented.
- **Maps to Objective:** Objective 1 & 3
- **Priority Rank:** 5

### High-Want Requirements

**REQ-06**: Purchasing Info Record Lookup for Pricing Context

- **Problem to Solve:** Contract recommendations are stronger when current pricing and supplier conditions from info records are included.
- **User Story:** As a buyer, I need the agent to include purchasing info record pricing data in its recommendation so that I can compare contracts on accurate current price.
- **Acceptance Criteria:**
  - Given a contract search result, when the agent retrieves pricing data from info records, then the recommendation displays the info record price alongside the contract price.
- **Priority Rank:** 1

---

## Non-Functional Requirements

### Performance

- **Latency:** Agent response (from user input to contract recommendation) should complete within 10 seconds under normal load.
- **Throughput:** The agent must support concurrent sessions from multiple buyers and requestors without degradation.

### Reliability

- **Availability:** Follows SAP BTP AI Core SLA; failures in the S/4HANA API layer must surface as clear error messages to the user.
- **Fallback:** If the S/4HANA contract API is unavailable, the agent informs the user and does not attempt partial actions.

### Explainability

- **Traceability:** Every contract recommendation must be traceable to the specific contracts returned by S/4HANA and the ranking logic applied.
- **Decision Logging:** Each agent execution must log the material description received, contracts retrieved, contract selected, and requisition number created.
- **Uncertainty Communication:** If the agent's confidence in matching the material description to a contract is low, it must flag this to the user before proceeding.

---

## Solution Architecture

**Architecture Overview:**  
A Python-based AI agent (A2A protocol) is deployed on SAP BTP AI Core and surfaced via SAP Joule embedded in SAP S/4HANA Cloud Public Edition. The agent communicates with S/4HANA through MCP tools generated from OData API specs. No pre-built MCP servers exist for the required APIs; MCP translation files are generated from the available OData specifications.

**Key Components:**

- **Procurement Agent (Python, A2A):** Core reasoning component; handles natural-language intake, orchestrates tool calls, applies contract ranking logic, and manages the user confirmation flow.
- **MCP Tool — Purchase Contracts (`API_PURCHASECONTRACT_PROCESS_SRV_0002`):** Reads active purchasing contracts from S/4HANA Cloud Public Edition.
- **MCP Tool — Purchase Requisition (`CE_PURCHASEREQUISITION_0001`):** Creates purchase requisitions in S/4HANA Cloud Public Edition.
- **MCP Tool — Purchasing Info Records (`API_INFORECORD_PROCESS_SRV`):** Retrieves current pricing and supplier conditions to enrich contract recommendations.
- **SAP Joule:** User interface layer; routes user messages to the agent and surfaces responses within S/4HANA.

**Integration Points:**

- S/4HANA Cloud Public Edition OData APIs — read (contracts, info records) and write (purchase requisition creation), synchronous, on-demand per user interaction.

**Deployment Environments:**

- SAP BTP AI Core (agent runtime), connected to SAP S/4HANA Cloud Public Edition via Agent Gateway.

### Agent Extensibility & Instrumentation

**Agent Extensibility:**  
The agent is designed with extension points to allow future capabilities to be added without modifying the core agent logic:
- **Additional contract filters:** e.g., plant-specific or category-specific contract selection rules
- **Additional document types:** e.g., extending from purchase requisition to purchase order in a future release
- **Approval notification:** e.g., triggering a notification to the approver after requisition creation

**Business Step Instrumentation:**  
All five business milestones (see Milestones section) must emit structured log statements to support observability in SAP BTP AI Core. Log pattern: `[MILESTONE_ID].[achieved|missed]: [description]`.

### Automation & Agent Behaviour

**Automation Level:** Autonomous agent with human confirmation gate

**Actions the system performs without human approval:**
- Query S/4HANA for matching purchasing contracts
- Retrieve purchasing info records for pricing enrichment
- Rank and select the recommended contract

**Actions that require human review or approval:**
- Creating the purchase requisition in S/4HANA (requires explicit user confirmation)

**Model or engine used:** Large language model via SAP Generative AI Hub (deployed on SAP BTP AI Core)

**Knowledge & data sources accessed:**
- SAP S/4HANA Cloud Public Edition — Purchasing Contracts (master data, read)
- SAP S/4HANA Cloud Public Edition — Purchasing Info Records (pricing data, read)
- SAP S/4HANA Cloud Public Edition — Purchase Requisitions (transactional, write)

**Tools or connectors invoked:**
- Purchase Contracts MCP tool (`API_PURCHASECONTRACT_PROCESS_SRV_0002`): search and retrieve active contracts — read-only
- Purchasing Info Records MCP tool (`API_INFORECORD_PROCESS_SRV`): retrieve pricing and supplier conditions — read-only
- Purchase Requisition MCP tool (`CE_PURCHASEREQUISITION_0001`): create purchase requisition — **write, high-impact**, requires user confirmation before invocation

**Guardrails & fail-safes:**
- The agent must never create a purchase requisition without explicit user confirmation in the same session.
- If no matching active contract is found, the agent informs the user and stops — it does not create an uncontracted requisition.
- If the S/4HANA API call fails during requisition creation, the agent surfaces the error to the user and does not retry silently.
- The agent must not modify or delete existing contracts or requisitions.
- If the user's input contains ambiguous or conflicting material information, the agent asks one clarifying question before proceeding.

---

## Milestones

### M1: Material Need Captured

- **Description:** The user has submitted a valid natural-language description of the material they need.
- **Achieved when:** The agent has parsed and understood the material request and is ready to begin the contract search.
- **Log on achievement:** `M1.achieved: material need captured from user input`
- **Log on miss:** `M1.missed: material description could not be parsed or was not provided`

### M2: Contracts Retrieved

- **Description:** The agent has successfully queried S/4HANA and received a list of matching active purchasing contracts.
- **Achieved when:** At least one active contract matching the described material is returned from S/4HANA.
- **Log on achievement:** `M2.achieved: matching contracts retrieved from S/4HANA`
- **Log on miss:** `M2.missed: no matching contracts found or S/4HANA query failed`

### M3: Best Contract Recommended

- **Description:** The agent has ranked the retrieved contracts and presented a recommendation with rationale to the user.
- **Achieved when:** The recommendation (contract, supplier, price, rationale) has been presented and the user has been asked to confirm or override.
- **Log on achievement:** `M3.achieved: contract recommendation presented to user`
- **Log on miss:** `M3.missed: contract ranking or recommendation presentation failed`

### M4: Purchase Requisition Created

- **Description:** The agent has created a purchase requisition in S/4HANA referencing the user-confirmed contract.
- **Achieved when:** S/4HANA returns a successful creation response with a requisition number.
- **Log on achievement:** `M4.achieved: purchase requisition created in S/4HANA`
- **Log on miss:** `M4.missed: purchase requisition creation failed or was not confirmed by user`

### M5: Confirmation Delivered

- **Description:** The user has received the requisition number and the referenced contract number as confirmation of the completed action.
- **Achieved when:** The confirmation message with both the requisition number and contract reference is displayed to the user in SAP Joule.
- **Log on achievement:** `M5.achieved: confirmation with requisition and contract reference delivered to user`
- **Log on miss:** `M5.missed: confirmation message was not delivered`

---

## Risks, Assumptions, and Dependencies

### Risks

- Contract data quality in S/4HANA: If contracts lack complete material or pricing data, the agent's ability to match and rank accurately will be limited.
- S/4HANA API availability: The agent's core functionality depends on the availability of three OData APIs; any downtime will block the full flow.
- User trust: If the agent makes an incorrect recommendation early on, users may lose confidence and revert to manual processes.

### Assumptions (Validate These)

- Active purchasing contracts in S/4HANA Cloud Public Edition contain sufficient material and pricing information for meaningful matching.
- The `API_PURCHASECONTRACT_PROCESS_SRV_0002` and `CE_PURCHASEREQUISITION_0001` APIs are accessible via Agent Gateway in the customer's landscape.
- SAP Joule is configured and available as the user interface in the customer's S/4HANA Cloud Public Edition tenant.
- MCP translation files can be generated from the available OData EDMX specifications for all three APIs.

### Dependencies

- SAP BTP AI Core — agent runtime and LLM access via SAP Generative AI Hub
- SAP S/4HANA Cloud Public Edition — contract, info record, and requisition OData APIs
- SAP Agent Gateway — connectivity between BTP AI Core and S/4HANA APIs
- SAP Joule — embedded interface for user interaction

---

## Open Questions

- What is the preferred contract ranking logic when both price and supplier preference criteria apply simultaneously — should price always take precedence, or is it configurable?
- Are there any plant- or purchasing-organisation-specific filters that should be applied to the contract search by default?
- Should the agent support multi-line material requests (more than one material in a single conversation turn) in the initial release?

---

## Appendix

### Glossary

- **Purchase Requisition (PR):** An internal document in SAP S/4HANA requesting the procurement of a material or service.
- **Purchasing Contract:** A long-term agreement in S/4HANA with a supplier for the supply of materials at agreed prices and conditions.
- **Purchasing Info Record:** A master data object in S/4HANA capturing current pricing and conditions for a material-supplier combination.
- **MCP (Model Context Protocol):** The protocol used to expose S/4HANA API capabilities as tools consumable by the AI agent.
- **A2A (Agent-to-Agent):** The communication protocol used by the Python agent for integration with SAP Joule.
- **Maverick Spending:** Procurement spend that bypasses approved contracts or procurement policies.

### References

- SAP S/4HANA Cloud — Purchase Contracts OData API: `sap.s4:apiResource:API_PURCHASECONTRACT_PROCESS_SRV_0002:v1`
- SAP S/4HANA Cloud — Purchase Requisition OData API: `sap.s4:apiResource:CE_PURCHASEREQUISITION_0001:v1`
- SAP S/4HANA Cloud — Purchasing Info Record OData API: `sap.s4:apiResource:API_INFORECORD_PROCESS_SRV:v1`
- SAP Reference Business Architecture — Source to Pay (BPS-324, BPS-328)
