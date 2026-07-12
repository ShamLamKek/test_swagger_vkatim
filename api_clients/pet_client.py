import requests

from models import PetSchema
from api_clients import BaseApiClient

class PetClient(BaseApiClient):
    def create_pet(self, pet: PetSchema) -> requests.Response:
        return self.post("/pet", json=pet.model_dump())

    def update_pet(self, pet: PetSchema) -> requests.Response:
        return self.put("/pet", json=pet.model_dump())

    def get_pet(self, pet_id: int) -> requests.Response:
        return self.get(f"/pet/{pet_id}")

    def delete_pet(self, pet_id: int) -> requests.Response:
        return self.delete(f"/pet/{pet_id}")

    def find_by_status(self, status: str) -> requests.Response:
        return self.get("/pet/findByStatus", params={"status": status})