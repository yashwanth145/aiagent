"""Configuration for the shop-fetching agent (OpenStreetMap)."""

# OSM shop=* values mapped to the grocery/retail categories we collect.
GROCERY_SHOP_TAGS: dict[str, str] = {
    "grocery": "Grocery Store",
    "supermarket": "Supermarket",
    "hypermarket": "Hypermarket",
    "convenience": "Convenience Store",
    "department_store": "Department Store",
    "discount": "Discount Store",
    "wholesale": "Wholesale Store",
    "general": "General Store",
    "organic": "Organic Store",
    "health_food": "Organic Store",
    "dairy": "Dairy Supply Store",
    "trade": "Imported Goods Store",
}

ALLOWED_GROCERY_CATEGORIES = frozenset(GROCERY_SHOP_TAGS.values())

CITIES = {
    "Bangalore": {
        # Bounding box: south, west, north, east
        "bbox": (12.80, 77.40, 13.20, 77.80),
        "aliases": ["Bengaluru", "Bangalore"],
        "tiles": (2, 2),
    },
    "Tumkur": {
        "bbox": (13.25, 77.05, 13.45, 77.20),
        "aliases": ["Tumakuru", "Tumkur"],
        "tiles": (1, 1),
    },
}

# Human-readable labels for common OSM tag values.
CATEGORY_LABELS = {
    "supermarket": "Supermarket",
    "convenience": "Convenience Store",
    "clothes": "Clothing Store",
    "electronics": "Electronics Store",
    "furniture": "Furniture Store",
    "hardware": "Hardware Store",
    "books": "Book Store",
    "florist": "Florist",
    "pet": "Pet Store",
    "bakery": "Bakery",
    "jewelry": "Jewelry Store",
    "shoes": "Shoe Store",
    "department_store": "Department Store",
    "alcohol": "Liquor Store",
    "chemist": "Chemist",
    "beauty": "Beauty Shop",
    "hairdresser": "Hairdresser",
    "laundry": "Laundry",
    "car_repair": "Car Repair",
    "car": "Car Dealer",
    "bicycle": "Bicycle Store",
    "sports": "Sports Store",
    "toys": "Toy Store",
    "wholesale": "Wholesale Store",
    "mall": "Shopping Mall",
    "kiosk": "Kiosk",
    "mobile_phone": "Mobile Phone Store",
    "gift": "Gift Shop",
    "optician": "Optician",
    "tailor": "Tailor",
    "restaurant": "Restaurant",
    "cafe": "Cafe",
    "fast_food": "Fast Food",
    "pharmacy": "Pharmacy",
    "bank": "Bank",
    "hotel": "Hotel",
    "guest_house": "Guest House",
    "travel_agency": "Travel Agency",
    "estate_agent": "Real Estate Agency",
    "insurance": "Insurance",
    "accountant": "Accounting",
    "lawyer": "Lawyer",
    "dentist": "Dentist",
    "doctors": "Doctor",
    "veterinary": "Veterinary",
    "fuel": "Fuel Station",
    "car_wash": "Car Wash",
    "yes": "Shop",
}

OVERPASS_API_URLS = [
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass-api.de/api/interpreter",
]
OVERPASS_TIMEOUT_SECONDS = 180
REQUEST_DELAY_SECONDS = 2.0
