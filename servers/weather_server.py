"""SynapseAI — Weather MCP Server.

City weather lookup with travel recommendations.
Evolved from Exercise 4 of the MCP & Agent Skills lab.

Run standalone:  python servers/weather_server.py
Test:            npx @modelcontextprotocol/inspector python servers/weather_server.py
"""

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("synapse-weather")

# ── Data ────────────────────────────────────────────────────
WEATHER: dict[str, dict] = {
    "halifax": {"temp_c": 12, "condition": "Foggy", "humidity": 85, "wind_kmh": 22},
    "toronto": {"temp_c": 18, "condition": "Sunny", "humidity": 45, "wind_kmh": 12},
    "vancouver": {"temp_c": 15, "condition": "Rainy", "humidity": 78, "wind_kmh": 18},
    "montreal": {"temp_c": 14, "condition": "Cloudy", "humidity": 60, "wind_kmh": 15},
    "calgary": {"temp_c": 8, "condition": "Windy", "humidity": 35, "wind_kmh": 40},
    "ottawa": {"temp_c": 16, "condition": "Partly Cloudy", "humidity": 55, "wind_kmh": 10},
}

POPULATIONS: dict[str, str] = {
    "halifax": "450,000",
    "toronto": "2,930,000",
    "vancouver": "662,000",
    "montreal": "1,780,000",
    "calgary": "1,340,000",
    "ottawa": "1,020,000",
}


# ── Tools ───────────────────────────────────────────────────

@mcp.tool()
def get_weather(city: str) -> str:
    """Get current weather for a Canadian city.

    Args:
        city: City name (e.g., 'Toronto', 'Halifax')
    """
    data = WEATHER.get(city.lower())
    if data:
        return (
            f"🌤️ Weather in {city.title()}:\n"
            f"   Temperature: {data['temp_c']}°C\n"
            f"   Condition: {data['condition']}\n"
            f"   Humidity: {data['humidity']}%\n"
            f"   Wind: {data['wind_kmh']} km/h"
        )
    available = ", ".join(c.title() for c in WEATHER)
    return f"No weather data for '{city}'. Available cities: {available}"


@mcp.tool()
def get_population(city: str) -> str:
    """Get the population of a Canadian city.

    Args:
        city: City name to look up
    """
    pop = POPULATIONS.get(city.lower())
    if pop:
        return f"👥 {city.title()} population: {pop}"
    available = ", ".join(c.title() for c in POPULATIONS)
    return f"No population data for '{city}'. Available: {available}"


@mcp.tool()
def compare_cities(city_a: str, city_b: str) -> str:
    """Compare weather and population between two cities.

    Args:
        city_a: First city name
        city_b: Second city name
    """
    wa = WEATHER.get(city_a.lower())
    wb = WEATHER.get(city_b.lower())
    if not wa:
        return f"No data for '{city_a}'."
    if not wb:
        return f"No data for '{city_b}'."

    pa = POPULATIONS.get(city_a.lower(), "N/A")
    pb = POPULATIONS.get(city_b.lower(), "N/A")

    warmer = city_a.title() if wa["temp_c"] > wb["temp_c"] else city_b.title()

    return (
        f"📊 {city_a.title()} vs {city_b.title()}:\n"
        f"   🌡️ Temperature: {wa['temp_c']}°C vs {wb['temp_c']}°C → {warmer} is warmer\n"
        f"   ☁️ Conditions: {wa['condition']} vs {wb['condition']}\n"
        f"   💧 Humidity: {wa['humidity']}% vs {wb['humidity']}%\n"
        f"   👥 Population: {pa} vs {pb}"
    )


@mcp.tool()
def recommend_city(preference: str) -> str:
    """Recommend the best Canadian city based on a preference.

    Args:
        preference: What the user prefers — 'warm', 'cool', 'sunny', 'calm', or 'lively'
    """
    pref = preference.lower()

    if pref == "warm":
        best = max(WEATHER, key=lambda c: WEATHER[c]["temp_c"])
    elif pref == "cool":
        best = min(WEATHER, key=lambda c: WEATHER[c]["temp_c"])
    elif pref == "sunny":
        best = next((c for c, w in WEATHER.items() if "sunny" in w["condition"].lower()), None)
        if not best:
            best = min(WEATHER, key=lambda c: WEATHER[c]["humidity"])
    elif pref == "calm":
        best = min(WEATHER, key=lambda c: WEATHER[c]["wind_kmh"])
    elif pref == "lively":
        # Largest population
        best = max(POPULATIONS, key=lambda c: int(POPULATIONS[c].replace(",", "")))
    else:
        return f"Unknown preference '{preference}'. Try: warm, cool, sunny, calm, lively."

    w = WEATHER[best]
    pop = POPULATIONS.get(best, "N/A")
    return (
        f"🏙️ Recommended for '{preference}': {best.title()}\n"
        f"   🌡️ {w['temp_c']}°C, {w['condition']}\n"
        f"   👥 Population: {pop}"
    )


# ── Resources ───────────────────────────────────────────────

@mcp.resource("weather://all")
def all_weather() -> str:
    """Return weather for all cities."""
    lines = []
    for city, w in WEATHER.items():
        lines.append(f"- {city.title()}: {w['temp_c']}°C, {w['condition']}")
    return "\n".join(lines)


@mcp.resource("weather://cities")
def available_cities() -> str:
    """Return list of available cities."""
    return "\n".join(f"- {c.title()}" for c in sorted(WEATHER))


if __name__ == "__main__":
    mcp.run()
