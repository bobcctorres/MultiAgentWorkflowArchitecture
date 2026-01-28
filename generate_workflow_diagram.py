import matplotlib.pyplot as plt
import networkx as nx
import numpy as np


def create_diagram(title, nodes, edges, node_labels=None, node_types=None, edge_labels=None, out_path=None):
    graph = nx.DiGraph()
    graph.add_nodes_from(nodes)
    graph.add_edges_from(edges)

    if node_labels is None:
        node_labels = {node: node for node in nodes}
    if node_types is None:
        node_types = {node: 'agent' for node in nodes}
    if edge_labels is None:
        edge_labels = {}

    plt.figure(figsize=(18, 12))
    plt.title(title, fontsize=16, fontweight='bold', pad=20)

    # --- Manual layout tuned for this project ---
    pos = {}
    hs = 2.2
    vs = 1.2

    # Primary flow
    pos["Customer Request"] = (0, 0)
    pos["OrchestratorAgent"] = (1.8 * hs, 0)

    # Specialist agents (fan-out)
    pos["InventoryAgent"] = (3.6 * hs, 1.8 * vs)
    pos["QuotingAgent"] = (3.6 * hs, 0)
    pos["SalesAgent"] = (3.6 * hs, -1.8 * vs)

    # Tools column
    pos["tool_get_all_inventory"] = (6.0 * hs, 2.4 * vs)
    pos["tool_get_stock_level"] = (6.0 * hs, 1.2 * vs)
    pos["tool_get_cash_balance"] = (6.0 * hs, 0)
    pos["tool_search_quote_history"] = (6.0 * hs, -1.2 * vs)
    pos["tool_get_supplier_delivery_date"] = (6.0 * hs, -2.4 * vs)
    pos["tool_record_transaction"] = (6.0 * hs, -3.6 * vs)
    pos["tool_generate_financial_report"] = (6.0 * hs, 3.6 * vs)

    # Data component
    pos["SQLite DB (munder_difflin.db)"] = (8.4 * hs, 0)

    # --- Styling ---
    node_colors = []
    node_shapes = []
    node_sizes = []

    for node in nodes:
        node_type = node_types.get(node, 'agent')
        if node_type == 'agent':
            node_colors.append('#6495ED')
            node_shapes.append('o')
            node_sizes.append(3200)
        elif node_type == 'tool':
            node_colors.append('#FFD700')
            node_shapes.append('s')
            node_sizes.append(3000)
        elif node_type == 'user':
            node_colors.append('#FF6347')
            node_shapes.append('d')
            node_sizes.append(2800)
        elif node_type == 'data':
            node_colors.append('#90EE90')
            node_shapes.append('h')
            node_sizes.append(3000)
        else:
            node_colors.append('#C0C0C0')
            node_shapes.append('p')
            node_sizes.append(2600)

    # Draw nodes
    for i, node in enumerate(nodes):
        nx.draw_networkx_nodes(
            graph,
            pos,
            nodelist=[node],
            node_color=[node_colors[i]],
            node_shape=node_shapes[i],
            node_size=node_sizes[i],
            edgecolors='black',
            linewidths=1.5,
            alpha=0.92,
        )

    # Draw node text labels
    for node, (x, y) in pos.items():
        label = node_labels.get(node, node)
        plt.text(
            x,
            y,
            label,
            fontsize=10.5,
            ha='center',
            va='center',
            fontweight='bold',
            bbox=dict(
                facecolor='white',
                alpha=0.85,
                edgecolor='lightgray',
                boxstyle='round,pad=0.5',
            ),
            zorder=5,
        )

    # Draw curved arrows
    from matplotlib.patches import FancyArrowPatch

    # Center of diagram (used to concave curves inward)
    center_x = sum(p[0] for p in pos.values()) / len(pos)
    center_y = sum(p[1] for p in pos.values()) / len(pos)

    for edge in edges:
        start_pos = pos[edge[0]]
        end_pos = pos[edge[1]]

        dx = end_pos[0] - start_pos[0]
        dy = end_pos[1] - start_pos[1]
        dist = float(np.sqrt(dx**2 + dy**2))
        if dist > 0:
            dxn, dyn = dx / dist, dy / dist
        else:
            dxn, dyn = 0.0, 0.0

        offset = 0.45
        start_adj = (start_pos[0] + offset * dxn, start_pos[1] + offset * dyn)
        end_adj = (end_pos[0] - offset * dxn, end_pos[1] - offset * dyn)

        mid_x = (start_adj[0] + end_adj[0]) / 2
        mid_y = (start_adj[1] + end_adj[1]) / 2

        if abs(mid_x - center_x) > abs(mid_y - center_y):
            curve_rad = 0.15 if mid_y > center_y else -0.15
        else:
            curve_rad = 0.15 if mid_x > center_x else -0.15

        arrow = FancyArrowPatch(
            start_adj,
            end_adj,
            connectionstyle=f"arc3,rad={curve_rad}",
            arrowstyle='-|>',
            mutation_scale=20,
            linewidth=2.0,
            color='black',
            alpha=0.9,
            zorder=10,
        )
        plt.gca().add_patch(arrow)

    # Edge labels (optional)
    if edge_labels:
        for edge, label in edge_labels.items():
            x1, y1 = pos[edge[0]]
            x2, y2 = pos[edge[1]]
            x = (x1 + x2) / 2
            y = (y1 + y2) / 2 + 0.18
            plt.text(
                x,
                y,
                label,
                fontsize=11,
                ha='center',
                va='center',
                fontweight='bold',
                color='darkblue',
                bbox=dict(facecolor='white', alpha=0.92, edgecolor='blue', boxstyle='round,pad=0.25'),
            )

    legend_elements = [
        plt.Line2D([0], [0], marker='d', color='w', markerfacecolor='#FF6347', markersize=14, label='User Interface'),
        plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='#6495ED', markersize=14, label='Agent'),
        plt.Line2D([0], [0], marker='s', color='w', markerfacecolor='#FFD700', markersize=14, label='Tool/Resource'),
        plt.Line2D([0], [0], marker='h', color='w', markerfacecolor='#90EE90', markersize=14, label='Data Component'),
    ]
    plt.legend(handles=legend_elements, loc='upper right', fontsize=11)

    plt.axis('off')
    plt.tight_layout()

    if out_path is None:
        out_path = title.replace(' ', '_').replace(':', '') + '.png'

    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Diagram saved as: {out_path}")


def beavers_choice_workflow_diagram(out_path: str = 'workflow_diagram.png'):
    nodes = [
        "Customer Request",
        "OrchestratorAgent",
        "InventoryAgent",
        "QuotingAgent",
        "SalesAgent",
        "tool_get_all_inventory",
        "tool_get_stock_level",
        "tool_get_cash_balance",
        "tool_search_quote_history",
        "tool_get_supplier_delivery_date",
        "tool_record_transaction",
        "tool_generate_financial_report",
        "SQLite DB (munder_difflin.db)",
    ]

    edges = [
        # User <-> Orchestrator
        ("Customer Request", "OrchestratorAgent"),
        ("OrchestratorAgent", "Customer Request"),

        # Orchestrator routes to specialists
        ("OrchestratorAgent", "InventoryAgent"),
        ("OrchestratorAgent", "QuotingAgent"),
        ("OrchestratorAgent", "SalesAgent"),

        # Specialists return results to orchestrator
        ("InventoryAgent", "OrchestratorAgent"),
        ("QuotingAgent", "OrchestratorAgent"),
        ("SalesAgent", "OrchestratorAgent"),

        # InventoryAgent tool calls
        ("InventoryAgent", "tool_get_all_inventory"),
        ("tool_get_all_inventory", "InventoryAgent"),
        ("InventoryAgent", "tool_get_stock_level"),
        ("tool_get_stock_level", "InventoryAgent"),
        ("InventoryAgent", "tool_get_cash_balance"),
        ("tool_get_cash_balance", "InventoryAgent"),
        ("InventoryAgent", "tool_generate_financial_report"),
        ("tool_generate_financial_report", "InventoryAgent"),
        ("InventoryAgent", "tool_get_supplier_delivery_date"),
        ("tool_get_supplier_delivery_date", "InventoryAgent"),
        ("InventoryAgent", "tool_record_transaction"),
        ("tool_record_transaction", "InventoryAgent"),

        # QuotingAgent tool calls
        ("QuotingAgent", "tool_get_stock_level"),
        ("tool_get_stock_level", "QuotingAgent"),
        ("QuotingAgent", "tool_search_quote_history"),
        ("tool_search_quote_history", "QuotingAgent"),
        ("QuotingAgent", "tool_get_cash_balance"),
        ("tool_get_cash_balance", "QuotingAgent"),

        # SalesAgent tool calls
        ("SalesAgent", "tool_get_stock_level"),
        ("tool_get_stock_level", "SalesAgent"),
        ("SalesAgent", "tool_get_supplier_delivery_date"),
        ("tool_get_supplier_delivery_date", "SalesAgent"),
        ("SalesAgent", "tool_get_cash_balance"),
        ("tool_get_cash_balance", "SalesAgent"),
        ("SalesAgent", "tool_record_transaction"),
        ("tool_record_transaction", "SalesAgent"),

        # Tools interact with DB
        ("tool_get_all_inventory", "SQLite DB (munder_difflin.db)"),
        ("SQLite DB (munder_difflin.db)", "tool_get_all_inventory"),
        ("tool_get_stock_level", "SQLite DB (munder_difflin.db)"),
        ("SQLite DB (munder_difflin.db)", "tool_get_stock_level"),
        ("tool_get_cash_balance", "SQLite DB (munder_difflin.db)"),
        ("SQLite DB (munder_difflin.db)", "tool_get_cash_balance"),
        ("tool_search_quote_history", "SQLite DB (munder_difflin.db)"),
        ("SQLite DB (munder_difflin.db)", "tool_search_quote_history"),
        ("tool_get_supplier_delivery_date", "SQLite DB (munder_difflin.db)"),
        ("SQLite DB (munder_difflin.db)", "tool_get_supplier_delivery_date"),
        ("tool_record_transaction", "SQLite DB (munder_difflin.db)"),
        ("SQLite DB (munder_difflin.db)", "tool_record_transaction"),
        ("tool_generate_financial_report", "SQLite DB (munder_difflin.db)"),
        ("SQLite DB (munder_difflin.db)", "tool_generate_financial_report"),
    ]

    # Node labels include purpose + helper function(s) from starter code.
    node_labels = {
        "Customer Request": "Customer Request\n(User input)",
        "OrchestratorAgent": "OrchestratorAgent\nRoutes intent → specialist agent\n(handle())",
        "InventoryAgent": "InventoryAgent\nInventory status + restock recs\n(handle())",
        "QuotingAgent": "QuotingAgent\nGenerate quote w/ discount + rationale\n(handle())",
        "SalesAgent": "SalesAgent\nFulfill order + optional restock\n(handle_order())",
        "tool_get_all_inventory": "tool_get_all_inventory\nPurpose: list in-stock items\nUses: get_all_inventory()",
        "tool_get_stock_level": "tool_get_stock_level\nPurpose: stock for one item\nUses: get_stock_level()",
        "tool_get_cash_balance": "tool_get_cash_balance\nPurpose: cash available\nUses: get_cash_balance()",
        "tool_search_quote_history": "tool_search_quote_history\nPurpose: find similar quotes\nUses: search_quote_history()",
        "tool_get_supplier_delivery_date": "tool_get_supplier_delivery_date\nPurpose: supplier ETA estimate\nUses: get_supplier_delivery_date()",
        "tool_record_transaction": "tool_record_transaction\nPurpose: write transaction\nUses: create_transaction()",
        "tool_generate_financial_report": "tool_generate_financial_report\nPurpose: assets + inventory value\nUses: generate_financial_report()",
        "SQLite DB (munder_difflin.db)": "SQLite DB\nTables: inventory, quotes,\nquote_requests, transactions",
    }

    node_types = {
        "Customer Request": "user",
        "OrchestratorAgent": "agent",
        "InventoryAgent": "agent",
        "QuotingAgent": "agent",
        "SalesAgent": "agent",
        "tool_get_all_inventory": "tool",
        "tool_get_stock_level": "tool",
        "tool_get_cash_balance": "tool",
        "tool_search_quote_history": "tool",
        "tool_get_supplier_delivery_date": "tool",
        "tool_record_transaction": "tool",
        "tool_generate_financial_report": "tool",
        "SQLite DB (munder_difflin.db)": "data",
    }

    edge_labels = {
        ("Customer Request", "OrchestratorAgent"): "request",
        ("OrchestratorAgent", "Customer Request"): "response",
        ("OrchestratorAgent", "InventoryAgent"): "route",
        ("OrchestratorAgent", "QuotingAgent"): "route",
        ("OrchestratorAgent", "SalesAgent"): "route",
        ("tool_record_transaction", "SQLite DB (munder_difflin.db)"): "write",
        ("SQLite DB (munder_difflin.db)", "tool_get_stock_level"): "read",
    }

    create_diagram(
        title="Beaver's Choice: Multi-Agent Workflow (Agents + Tools)",
        nodes=nodes,
        edges=edges,
        node_labels=node_labels,
        node_types=node_types,
        edge_labels=edge_labels,
        out_path=out_path,
    )


if __name__ == '__main__':
    beavers_choice_workflow_diagram('workflow_diagram.png')
