#!/usr/bin/env python3
"""Fetch grocery-category shops with phone numbers in Tumkur only."""

from pathlib import Path

from config import ALLOWED_GROCERY_CATEGORIES
from shop_agent import ShopFetcherAgent

TUMKUR = "Tumkur"


def main() -> int:
    agent = ShopFetcherAgent()

    print("Grocery Shop Fetcher Agent (OpenStreetMap)")
    print(f"Area: {TUMKUR} only")
    print("Categories:", ", ".join(sorted(ALLOWED_GROCERY_CATEGORIES)))
    print("Rule: Only shops with a valid phone number are included.\n")

    shops = agent.fetch_all(city_names=[TUMKUR])

    output_dir = Path(__file__).parent / "output"
    json_path, csv_path = agent.save_results(
        shops,
        output_dir,
        cities=[TUMKUR],
        filename_prefix="shops_tumkur",
    )

    print(f"\nDone! {len(shops)} shops saved.")
    print(f"  JSON: {json_path}")
    print(f"  CSV:  {csv_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
