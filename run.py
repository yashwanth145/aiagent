#!/usr/bin/env python3
"""Run the grocery shop-fetching agent for Bangalore and Tumkur."""

from pathlib import Path

from config import ALLOWED_GROCERY_CATEGORIES
from shop_agent import ShopFetcherAgent


def main() -> int:
    agent = ShopFetcherAgent()

    print("Grocery Shop Fetcher Agent (OpenStreetMap)")
    print("Areas: Bangalore, Tumkur")
    print("Categories:", ", ".join(sorted(ALLOWED_GROCERY_CATEGORIES)))
    print("Rule: Only shops with a valid phone number are included.\n")

    shops = agent.fetch_all()

    output_dir = Path(__file__).parent / "output"
    json_path, csv_path = agent.save_results(shops, output_dir)

    print(f"\nDone! {len(shops)} shops saved.")
    print(f"  JSON: {json_path}")
    print(f"  CSV:  {csv_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
