# Beaver's Choice Paper Company — Multi-Agent Inventory + Quoting System

## System overview
This project implements a **4-agent** system (max 5 allowed) using the **smolagents** framework:

- **OrchestratorAgent**: routes each customer request to the correct specialist.
- **InventoryAgent**: answers stock questions and recommends reorders when stock falls below thresholds.
- **QuotingAgent**: generates prices using unit prices, bulk discount tiers, and historical quote anchors.
- **SalesAgent**: finalizes purchases when possible, handles restock-on-demand, and records DB transactions.

All customer-facing outputs include the details needed to make a decision (item, quantity, total price, availability), and provide **brief rationale** (discount and history usage) without exposing sensitive internal details.

## Workflow diagram
See `workflow_diagram.png`.

## Tools and starter helpers used
Each agent uses tools built on the provided helper functions:

- `tool_record_transaction` → `create_transaction`
- `tool_get_all_inventory` → `get_all_inventory`
- `tool_get_stock_level` → `get_stock_level`
- `tool_get_supplier_delivery_date` → `get_supplier_delivery_date`
- `tool_get_cash_balance` → `get_cash_balance`
- `tool_generate_financial_report` → `generate_financial_report`
- `tool_search_quote_history` → `search_quote_history`

## Pricing + decision strategy
- **Bulk discount tiers** (customer-facing): 3% (500+), 5% (1000+), 8% (2000+), 12% (5000+).
- **Competitiveness**: when historical quotes exist, the quote is gently adjusted to remain competitive.
- **Fulfillment**:
  - If in-stock: immediate sale.
  - If partially in-stock: SalesAgent can place a restock order (if cash allows), estimate supplier delivery, then proceed.
  - If item is not carried or cannot be financed: request is declined with a clear reason.

## Evaluation results (quote_requests_sample.csv)
The provided harness was executed end-to-end and wrote results to `test_results.csv`.

- Quote responses generated: **10**
- Orders finalized (cash-impacting): **5**
- Requests not fulfilled: **2**
- Cash balance changed on **5** different requests
- Initial cash (from results): **$45,059.70** → Final cash: **$45,227.70**
- Initial inventory value (from results): **$4,940.30** → Final inventory value: **$4,734.30**

### Strengths observed
- **Responsive routing**: the orchestrator reliably separates inventory, quote, and purchase flows.
- **Traceable pricing**: quotes explain discounts and availability.
- **Operational realism**: the system declines requests for items not in the catalog (inventory coverage is intentionally partial), preventing over-promising.

## Improvements to implement next
1) **Better item extraction & synonym handling**: expand product-name parsing using a small catalog embedding / fuzzy matching so more requests map to the right item.
2) **Delivery-aware negotiation**: if stock is low and supplier delivery is late, add a negotiation step (suggest alternative items, split shipments, or partial fulfillment options).
3) **Business-advisor agent (optional 5th agent)**: periodically call `generate_financial_report` and suggest new reorder policies or discount thresholds.
