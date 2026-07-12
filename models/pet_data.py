"""
Дефолтное значение животного
"""

DEFAULT_PET_DATA = {
    "id": 1,
    "category": {
        "id": 1,
        "name": "Cats"
    },
    "name": "Барсик",
    "photoUrls": [
        "https://example.com/cat.jpg"
    ],
    "tags": [
        {
            "id": 1,
            "name": "friendly"
        }
    ],
    "status": "available",
}

def build_pet_data(**overrides) -> dict:
    pet_data = DEFAULT_PET_DATA.copy()
    pet_data.update(overrides)
    return pet_data
