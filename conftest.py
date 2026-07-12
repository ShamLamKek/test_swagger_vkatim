import pytest

from api_clients.pet_client import PetClient

BASE_URL = "https://petstore.swagger.io/v2"


@pytest.fixture(scope="session")
def pet_client() -> PetClient:
    return PetClient(base_url=BASE_URL)