"""Core shop-fetching agent for Bangalore and Tumkur (OpenStreetMap)."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from config import ALLOWED_GROCERY_CATEGORIES, CITIES, GROCERY_SHOP_TAGS
from overpass_client import OverpassClient
from phone_utils import normalize_indian_phone

PHONE_TAGS = ("phone", "contact:phone", "contact:mobile")
NAME_TAGS = ("name", "brand", "operator")


def _raw_phone(tags: dict[str, str]) -> str:
    for key in PHONE_TAGS:
        value = tags.get(key, "").strip()
        if value:
            return value
    return ""


def _shop_name(tags: dict[str, str]) -> str:
    for key in NAME_TAGS:
        value = tags.get(key, "").strip()
        if value:
            return value
    return ""


def _grocery_category(tags: dict[str, str]) -> str | None:
    shop_value = tags.get("shop", "").strip()
    if not shop_value:
        return None
    return GROCERY_SHOP_TAGS.get(shop_value)


def _address(tags: dict[str, str]) -> str:
    parts = []
    for key in (
        "addr:housenumber",
        "addr:street",
        "addr:suburb",
        "addr:city",
        "addr:postcode",
    ):
        value = tags.get(key, "").strip()
        if value:
            parts.append(value)
    if parts:
        return ", ".join(parts)
    return tags.get("addr:full", "").strip()


def _osm_id(element: dict[str, Any]) -> str:
    return f"{element.get('type', 'node')}/{element.get('id', '')}"


def _element_to_shop(element: dict[str, Any], city: str) -> dict[str, str] | None:
    tags = element.get("tags", {})
    phone = normalize_indian_phone(_raw_phone(tags))
    if not phone:
        return None

    category = _grocery_category(tags)
    if not category or category not in ALLOWED_GROCERY_CATEGORIES:
        return None

    name = _shop_name(tags)
    if not name:
        return None

    return {
        "shop_name": name,
        "category": category,
        "phone_number": phone,
        "city": city,
        "address": _address(tags),
        "osm_id": _osm_id(element),
    }


class ShopFetcherAgent:
    """Fetches grocery/retail shops with name, category, and phone from OpenStreetMap."""

    def __init__(self) -> None:
        self.client = OverpassClient()
        self._seen_ids: set[str] = set()

    def _add_element(
        self, element: dict[str, Any], city: str, results: list[dict]
    ) -> None:
        osm_id = _osm_id(element)
        if osm_id in self._seen_ids:
            return

        shop = _element_to_shop(element, city)
        if shop:
            self._seen_ids.add(osm_id)
            results.append(shop)

    def fetch_city(self, city_name: str) -> list[dict[str, str]]:
        city = CITIES[city_name]
        south, west, north, east = city["bbox"]
        results: list[dict[str, str]] = []

        tile_rows, tile_cols = city.get("tiles", (1, 1))
        print(f"  Querying OpenStreetMap (bbox: {south},{west},{north},{east})...")
        try:
            if tile_rows > 1 or tile_cols > 1:
                elements = self.client.fetch_places_tiled(
                    south, west, north, east, rows=tile_rows, cols=tile_cols
                )
            else:
                elements = self.client.fetch_places_in_bbox(south, west, north, east)
        except RuntimeError as exc:
            print(f"  Error: {exc}")
            return results

        print(
            f"  Received {len(elements)} grocery shops from OSM, "
            "filtering for valid phone numbers..."
        )
        for element in elements:
            self._add_element(element, city_name, results)

        return results

    def fetch_all(self, city_names: list[str] | None = None) -> list[dict[str, str]]:
        targets = city_names or list(CITIES.keys())
        all_shops: list[dict[str, str]] = []

        for city_name in targets:
            if city_name not in CITIES:
                print(f"\nSkipping unknown city: {city_name}")
                continue
            print(f"\nFetching shops in {city_name}...")
            city_shops = self.fetch_city(city_name)
            print(f"  Found {len(city_shops)} shops with phone numbers in {city_name}")
            all_shops.extend(city_shops)

        return all_shops

    @staticmethod
    def save_results(
        shops: list[dict[str, str]],
        output_dir: Path,
        *,
        cities: list[str] | None = None,
        filename_prefix: str = "shops",
    ) -> tuple[Path, Path]:
        output_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

        json_path = output_dir / f"{filename_prefix}_{timestamp}.json"
        csv_path = output_dir / f"{filename_prefix}_{timestamp}.csv"

        payload = {
            "source": "OpenStreetMap",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "cities": cities or list(CITIES.keys()),
            "categories": sorted(ALLOWED_GROCERY_CATEGORIES),
            "total_shops": len(shops),
            "shops": shops,
        }
        json_path.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
        )

        headers = ["shop_name", "category", "phone_number", "city", "address"]
        lines = [",".join(headers)]
        for shop in shops:
            row = [shop.get(h, "").replace('"', '""') for h in headers]
            lines.append(",".join(f'"{v}"' for v in row))
        csv_path.write_text("\n".join(lines), encoding="utf-8")

        return json_path, csv_path
