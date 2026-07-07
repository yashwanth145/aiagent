"""OpenStreetMap Overpass API client."""

from __future__ import annotations

import time
from typing import Any

import requests

from config import (
    GROCERY_SHOP_TAGS,
    OVERPASS_API_URLS,
    OVERPASS_TIMEOUT_SECONDS,
    REQUEST_DELAY_SECONDS,
)

USER_AGENT = "aiagent-shop-fetcher/1.0 (local research project)"


class OverpassClient:
    def __init__(self, api_urls: list[str] | None = None) -> None:
        self.api_urls = api_urls or OVERPASS_API_URLS
        self._session = requests.Session()
        self._session.headers.update({"User-Agent": USER_AGENT})

    def query(self, overpass_ql: str) -> dict[str, Any]:
        last_error: Exception | None = None
        for api_url in self.api_urls:
            try:
                response = self._session.post(
                    api_url,
                    data={"data": overpass_ql},
                    timeout=OVERPASS_TIMEOUT_SECONDS + 30,
                )
                if not response.ok:
                    raise RuntimeError(
                        f"Overpass API error ({response.status_code}): "
                        f"{response.text[:300]}"
                    )
                time.sleep(REQUEST_DELAY_SECONDS)
                return response.json()
            except (RuntimeError, requests.RequestException) as exc:
                last_error = exc
                print(f"    Mirror failed ({api_url}): {exc}")
                continue
        raise RuntimeError(f"All Overpass mirrors failed. Last error: {last_error}")

    def _bbox_query(
        self,
        south: float,
        west: float,
        north: float,
        east: float,
        shop_types: tuple[str, ...] | None = None,
    ) -> str:
        bbox = f"{south},{west},{north},{east}"
        types = shop_types or tuple(GROCERY_SHOP_TAGS.keys())
        phone_keys = ("phone", "contact:phone", "contact:mobile")
        lines = [
            f'  node["shop"="{shop_type}"]["{phone_key}"]({bbox});'
            f'\n  way["shop"="{shop_type}"]["{phone_key}"]({bbox});'
            for shop_type in types
            for phone_key in phone_keys
        ]
        joined = "\n".join(lines)
        return f"""
[out:json][timeout:{OVERPASS_TIMEOUT_SECONDS}];
(
{joined}
);
out center tags;
"""

    def fetch_places_in_bbox(
        self, south: float, west: float, north: float, east: float
    ) -> list[dict[str, Any]]:
        data = self.query(self._bbox_query(south, west, north, east))
        return data.get("elements", [])

    def fetch_places_tiled(
        self,
        south: float,
        west: float,
        north: float,
        east: float,
        rows: int = 2,
        cols: int = 2,
    ) -> list[dict[str, Any]]:
        lat_step = (north - south) / rows
        lon_step = (east - west) / cols
        elements: list[dict[str, Any]] = []
        seen: set[str] = set()

        for row in range(rows):
            for col in range(cols):
                tile_south = south + row * lat_step
                tile_north = south + (row + 1) * lat_step
                tile_west = west + col * lon_step
                tile_east = west + (col + 1) * lon_step
                print(
                    f"    Tile [{row + 1},{col + 1}/{rows}x{cols}]: "
                    f"{tile_south:.3f},{tile_west:.3f} -> "
                    f"{tile_north:.3f},{tile_east:.3f}"
                )
                try:
                    tile_elements = self.fetch_places_in_bbox(
                        tile_south, tile_west, tile_north, tile_east
                    )
                except RuntimeError as exc:
                    print(f"    Skipping tile: {exc}")
                    continue

                for element in tile_elements:
                    key = f"{element.get('type')}/{element.get('id')}"
                    if key not in seen:
                        seen.add(key)
                        elements.append(element)

        return elements
