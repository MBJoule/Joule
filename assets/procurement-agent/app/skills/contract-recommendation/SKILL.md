---
name: contract-recommendation
description: Guides the agent through contract search, ranking, and purchase requisition creation for a material request from SAP S/4HANA
---

# Contract Recommendation Skill

## Purpose

This skill guides you through the full procurement flow: from understanding a natural-language material request to creating a purchase requisition referencing the best matching purchasing contract in SAP S/4HANA.

## When to Use This Skill

Load and follow this skill whenever the user describes a material they need to procure, requests a purchase requisition, or asks about purchasing contracts for a material.

## Instructions

### Step 1: Understand the Material Request

1. Read the user's message and identify the material they need.
2. If the material description is ambiguous or too vague to query (e.g. "some parts"), ask **exactly one** targeted clarifying question such as: "Could you describe the material in more detail — for example, the material type, dimensions, or a part number if you have one?"
3. Do NOT ask more than one clarifying question before querying.

### Step 2: Search for Active Purchasing Contracts

1. Use the Purchase Contracts MCP tool to search for active purchasing contracts matching the described material.
2. Apply the following filters:
   - Only return active contracts (validity start date ≤ today, validity end date ≥ today)
   - Match on material description, material number, or material group if available
3. Set page size to a maximum of 100.
4. Retrieve: contract number, supplier name (Supplier), material description, validity start date, validity end date, and net price per unit.

**If no active contracts are found:**
- Inform the user clearly: "I could not find any active purchasing contracts for [material description] in S/4HANA."
- Do NOT proceed to requisition creation.
- Stop here.

### Step 3: Retrieve Pricing from Purchasing Info Records

1. For each contract returned, use the Purchasing Info Records MCP tool to retrieve current pricing and supplier conditions.
2. Retrieve: net price (current), currency, and preferred supplier flag if available.
3. If the info record call fails for a specific contract, omit the info record price for that contract row and proceed — do not block the entire recommendation.

### Step 4: Rank Contracts and Present Recommendation

Rank contracts using the following logic:
1. **Primary sort**: Lowest net price (use info record net price if available; fall back to contract net price)
2. **Secondary sort**: Preferred supplier flag (contracts with a preferred supplier rank higher)

Present the top 3 ranked contracts (or fewer if less than 3 found) in a clear table or list:

| Rank | Contract # | Supplier | Contracted Price | Current Info Record Price | Ranking Reason |
|------|------------|----------|-----------------|--------------------------|----------------|
| 1    | ...        | ...      | ...             | ...                       | Lowest price   |
| 2    | ...        | ...      | ...             | ...                       | Preferred supplier |
| 3    | ...        | ...      | ...             | ...                       | ...            |

After presenting the table, ask the user:
> "I recommend Contract [#] with [Supplier] as the best option. Would you like me to create a purchase requisition referencing this contract, or would you prefer to select a different one? Please confirm your choice."

**Wait for explicit user confirmation before proceeding.**

### Step 5: Collect Requisition Details

If the user confirms (e.g. "Yes", "Go ahead", "Create the requisition with Contract X"):

1. Confirm you have the following information:
   - Material description (from user input)
   - Confirmed contract number
   - Quantity and unit of measure — if not provided, ask: "How many units do you need, and what is the unit of measure (e.g. EA, KG, M)?"
   - Purchasing organisation — derive from the confirmed contract if available; otherwise ask the user

2. Do NOT proceed to creation until you have quantity and unit of measure.

### Step 6: Create the Purchase Requisition

1. Use the Purchase Requisition MCP tool to create a purchase requisition with:
   - Material description from user input
   - Confirmed contract number as the contract reference
   - Quantity and unit of measure confirmed in Step 5
   - Purchasing organisation from the contract or user
2. This is a **write operation** — only call this tool after the user has explicitly confirmed.

**On success:**
- Return a confirmation message:
  > "Your purchase requisition **[PR Number]** has been created successfully, referencing contract **[Contract Number]** with **[Supplier Name]**."

**On failure (MCP tool returns an error):**
- Relay the error message verbatim to the user.
- Do NOT retry silently.
- Do NOT create a second requisition.

### Step 7: Handle Guardrails

At all times:
- **Never reference an expired or inactive contract.** Check validity dates before including a contract in the recommendation. Exclude contracts where `ValidityEndDate` < today.
- **Never modify or delete existing contracts or requisitions.**
- **Never skip the user confirmation gate.** If the user asks you to "just create it without asking", explain: "For compliance and accuracy, I need your explicit confirmation before creating any document in SAP S/4HANA."
- **Relay all MCP tool errors verbatim** without suggesting workarounds or retrying silently.

## Decision Summary

| Situation | Action |
|-----------|--------|
| Material description is ambiguous | Ask one clarifying question |
| No active contracts found | Inform user and stop |
| Multiple contracts found | Rank by price then preferred supplier, present top 3 |
| User confirms recommended contract | Proceed to Step 5 |
| User selects different contract | Use user's selected contract, proceed to Step 5 |
| Quantity/UoM missing | Ask user before creating requisition |
| MCP tool error | Relay error verbatim, do not retry |
| User wants to skip confirmation | Decline and explain |
