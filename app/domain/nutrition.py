"""Nutrition arithmetic independent from HTTP, storage and providers."""

def totals(items):
    return {
        k: round(sum(float(i.get(k, 0)) * float(i.get("grams", 100)) / 100 for i in items), 2)
        for k in ("calories", "protein", "carbs", "fat")
    }

