"""SynapseAI — Shop MCP Server.

Product catalog with pricing, discounts, shipping, and multi-store inventory.
Evolved from Exercise 3 of the MCP & Agent Skills lab.

Run standalone:  python servers/shop_server.py
Test:            npx @modelcontextprotocol/inspector python servers/shop_server.py
"""

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("synapse-shop")

# ── Data ────────────────────────────────────────────────────
PRODUCTS = {
    "LAPTOP-001": {"name": "ProBook 15", "price": 999.99, "stock": 45, "weight_kg": 2.1, "category": "laptops"},
    "LAPTOP-002": {"name": "UltraSlim 13", "price": 1299.99, "stock": 12, "weight_kg": 1.3, "category": "laptops"},
    "MOUSE-001": {"name": "ErgoClick Pro", "price": 49.99, "stock": 200, "weight_kg": 0.12, "category": "peripherals"},
    "KB-001": {"name": "MechType 75", "price": 129.99, "stock": 78, "weight_kg": 0.8, "category": "peripherals"},
    "MONITOR-001": {"name": "ClearView 27 4K", "price": 449.99, "stock": 30, "weight_kg": 5.4, "category": "displays"},
    "HEADSET-001": {"name": "SonicPro X", "price": 89.99, "stock": 150, "weight_kg": 0.3, "category": "audio"},
}

STORE_INVENTORY = {
    "LAPTOP-001": {"Downtown": 15, "Airport Mall": 8, "Suburb Plaza": 22},
    "LAPTOP-002": {"Downtown": 3, "Airport Mall": 5, "Suburb Plaza": 4},
    "MOUSE-001": {"Downtown": 75, "Airport Mall": 45, "Suburb Plaza": 80},
    "KB-001": {"Downtown": 30, "Airport Mall": 20, "Suburb Plaza": 28},
    "MONITOR-001": {"Downtown": 10, "Airport Mall": 8, "Suburb Plaza": 12},
    "HEADSET-001": {"Downtown": 50, "Airport Mall": 40, "Suburb Plaza": 60},
}


# ── Tools ───────────────────────────────────────────────────

@mcp.tool()
def get_product_info(product_id: str) -> str:
    """Look up detailed product information by ID.

    Args:
        product_id: The product identifier (e.g., 'LAPTOP-001')
    """
    p = PRODUCTS.get(product_id.upper())
    if p:
        return (
            f"📦 {p['name']} ({product_id.upper()})\n"
            f"   Price: ${p['price']:.2f}\n"
            f"   Stock: {p['stock']} units\n"
            f"   Weight: {p['weight_kg']} kg\n"
            f"   Category: {p['category']}"
        )
    available = ", ".join(PRODUCTS)
    return f"Product '{product_id}' not found. Available: {available}"


@mcp.tool()
def search_products(query: str) -> str:
    """Search products by name, category, or ID.

    Args:
        query: Search term (matches against name, category, or product ID)
    """
    q = query.lower()
    results = []
    for pid, p in PRODUCTS.items():
        if q in pid.lower() or q in p["name"].lower() or q in p["category"].lower():
            results.append(f"📦 {pid}: {p['name']} — ${p['price']:.2f} ({p['stock']} in stock)")
    return "\n".join(results) if results else "No products matching your search."


@mcp.tool()
def calculate_discount(price: float, discount_percent: float) -> str:
    """Calculate the discounted price and savings.

    Args:
        price: Original price in dollars
        discount_percent: Discount percentage (e.g., 15 for 15%)
    """
    discounted = price * (1 - discount_percent / 100)
    savings = price - discounted
    return (
        f"💰 Original: ${price:.2f} | Discount: {discount_percent}% | "
        f"Final: ${discounted:.2f} | You save: ${savings:.2f}"
    )


@mcp.tool()
def check_shipping(destination: str, weight_kg: float) -> str:
    """Estimate shipping cost and delivery time.

    Args:
        destination: Destination city or country
        weight_kg: Package weight in kilograms
    """
    base_cost = 5.99
    per_kg = 2.50
    cost = base_cost + (weight_kg * per_kg)
    dest_lower = destination.lower()
    if any(c in dest_lower for c in ["canada", "halifax", "toronto", "vancouver", "montreal"]):
        days = 3
        label = "Domestic (Canada)"
    elif any(c in dest_lower for c in ["usa", "new york", "chicago", "los angeles"]):
        days = 5
        label = "North America"
    else:
        days = 10
        label = "International"
    return (
        f"🚚 Shipping to {destination} ({label})\n"
        f"   Cost: ${cost:.2f} | Weight: {weight_kg} kg\n"
        f"   Estimated delivery: {days} business days"
    )


@mcp.tool()
def check_inventory_across_stores(product_id: str) -> str:
    """Check stock levels of a product across all store locations.

    Args:
        product_id: The product identifier (e.g., 'MOUSE-001')
    """
    stores = STORE_INVENTORY.get(product_id.upper())
    if stores:
        lines = [f"📍 {store}: {qty} units" for store, qty in stores.items()]
        best = max(stores, key=stores.get)
        return (
            f"Inventory for {product_id.upper()}:\n"
            + "\n".join(f"   {line}" for line in lines)
            + f"\n   ⭐ Most stock: {best} ({stores[best]} units)"
        )
    return f"Product '{product_id}' not in inventory."


# ── Resources ───────────────────────────────────────────────

@mcp.resource("shop://catalog")
def catalog() -> str:
    """Return the full product catalog."""
    lines = []
    for pid, p in PRODUCTS.items():
        lines.append(f"- {pid}: {p['name']} — ${p['price']:.2f} ({p['category']})")
    return "\n".join(lines)


@mcp.resource("shop://categories")
def categories() -> str:
    """Return all product categories."""
    cats = sorted(set(p["category"] for p in PRODUCTS.values()))
    return "\n".join(f"- {c}" for c in cats)


if __name__ == "__main__":
    mcp.run()
