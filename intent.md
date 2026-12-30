# Procurement Agent — Natural-Language Material Requests

AI agent that lets buyers and requestors describe material needs in plain language, finds the best matching purchasing contract in SAP S/4HANA, and creates the purchase requisition referencing that contract.

## Business challenge

Buyers and requestors manually search for the right purchasing contract before raising a material request. This leads to wrong contract selections, delayed requisitions, and maverick spending. An AI agent should interpret free-text material requests, identify the best contract (lowest price, preferred supplier), and create the purchase requisition automatically.

## Business Goals & Success Criteria

| Metric | Baseline | Target | Timeline | Process / Capability | Source |
|--------|----------|--------|----------|----------------------|--------|
| Wrong contract selections on purchase requisitions | — | 0% (zero wrong contract selections) | — | Contract-driven Purchase Requisition | user |

## Key Milestones

1. **Material need captured** — User submits a natural-language description of the material required.
2. **Contracts retrieved** — Agent queries S/4HANA and returns matching purchasing contracts.
3. **Best contract recommended** — Agent ranks contracts and presents recommendation with rationale (price, supplier preference).
4. **Purchase requisition created** — Agent creates the purchase requisition in S/4HANA referencing the selected contract.
5. **Confirmation delivered** — User receives a confirmation with the requisition number and contract reference.

## Business Architecture (RBA)

### End-to-End Process

Source to Pay (generic)

### Process Hierarchy

```
Source to Pay (E2E)
└── Plan to Optimize Sourcing and Procurement (generic)
    └── Develop spend strategy and plans (BPS-324)
        └── Clarify purchasing requirements
└── Source to Contract (generic)
    └── Manage procurement contracts (BPS-328)
        └── Manage procurement contracts
```

### Summary

The agent maps to the Source to Pay E2E — specifically clarifying purchasing requirements (BPS-324) and managing procurement contracts (BPS-328). The agent automates the lookup and selection of the right contract and the downstream creation of the purchase requisition.

## Fit Gap Analysis

| Requirement (business) | Standard asset(s) found | API ORD ID | MCP Server ORD ID | MCP Server Version | Webhook API ORD ID | Data Product ORD ID | Gap? | Notes / assumptions |
|---|---|---|---|---|---|---|---|---|
| Search & retrieve purchasing contracts from S/4HANA | SAP S/4HANA Cloud Public Edition — Operational Procurement Contract Management (SC354) | `sap.s4:apiResource:API_PURCHASECONTRACT_PROCESS_SRV_0002:v1` | — | — | — | — | No | No MCP server found; MCP translation file must be generated from OData spec |
| Recommend best contract (price / supplier) | SAP S/4HANA Cloud Public Edition — Purchase Price Management (SC3110) | `sap.s4:apiResource:API_INFORECORD_PROCESS_SRV:v1` | — | — | — | — | Maybe | Ranking logic must be custom; pricing data available via info records |
| Create purchase requisition referencing contract | SAP S/4HANA Cloud Public Edition — Operational Procurement Contract Management (SC354) | `sap.s4:apiResource:CE_PURCHASEREQUISITION_0001:v1` | — | — | — | — | No | OData API available; MCP translation file needed |
| Natural-language understanding & agent reasoning | SAP AI Core / Joule | — | — | — | — | — | No | Covered by AI Agent (Python, A2A protocol) on SAP BTP |

> Note: Purchase Orders (REST), Manage Purchasing Contract (SOAP), and several OP-prefixed OData APIs were returned by discovery but are **not available** in the connected system and have been excluded.

### Key findings

- SAP S/4HANA Cloud Public Edition covers contract management and purchase requisition creation through standard OData APIs (`API_PURCHASECONTRACT_PROCESS_SRV_0002`, `CE_PURCHASEREQUISITION_0001`).
- No pre-built MCP servers were found for any of the relevant APIs; MCP translation files will need to be generated from the OData specs.
- Contract recommendation ranking (lowest price / preferred supplier) requires custom logic inside the agent using data from purchasing info records.
- The agent will be surfaced via SAP Joule embedded in S/4HANA Cloud Public Edition.
- SAP Fieldglass and SAP Ariba capabilities returned by fit-gap are not relevant to this use case (direct material / internal requisition scenario).

## Recommendations

### AI Procurement Agent on SAP BTP

#### Executive Summary

Python A2A agent on BTP integrating S/4HANA contract & requisition APIs via Joule.

#### Recommended Solution

A pro-code Python agent (A2A protocol) deployed on SAP BTP AI Core. The agent interprets natural-language material requests, queries purchasing contracts via the S/4HANA OData API, ranks them by price and supplier preference, and creates a purchase requisition referencing the selected contract. The agent is surfaced through SAP Joule embedded in S/4HANA Cloud Public Edition.

MCP translation files are generated from the available OData specs:
- `API_PURCHASECONTRACT_PROCESS_SRV_0002` — read contracts
- `CE_PURCHASEREQUISITION_0001` — create requisitions
- `API_INFORECORD_PROCESS_SRV` — retrieve pricing / info records

#### Recommended solution category

AI Agent

#### Intent fit

92%
