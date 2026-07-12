import pytest

from models import PetSchema, CategorySchema, TagSchema


"""
Создаем новое животное по дефолтным значениям
"""
@pytest.fixture
def create_valid_pet() -> PetSchema:
    return PetSchema(
        id=1,
        category=CategorySchema(
            id=1,
            name="Cats"
        ),
        name="Барсик",
        photoUrls=["https://example.com/cat.jpg"],
        tags = [TagSchema
                (id=1, name="friendly")
        ],
        status="available",
    )
