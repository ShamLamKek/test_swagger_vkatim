import pytest
from pydantic import ValidationError

from models import PetSchema, CategorySchema
from api_clients import PetClient
from helpers.pet import assert_pets_equal
from models import build_pet_data
import allure


@allure.epic("Petstore API")
@allure.feature("Pet")
@allure.story("Позитивные запросы создание питомца")
@pytest.mark.regression
@pytest.mark.api
class TestCreatePetSuccess:
    """Базовое успешное создание и вариации допустимых значений полей."""

    @pytest.mark.smoke
    def test_create_pet_success(self, pet_client: PetClient, create_valid_pet: PetSchema):
        with allure.step("Отправить запрос на создание питомца"):
            response = pet_client.create_pet(create_valid_pet)
        with allure.step("Проверить статус код"):
            assert response.status_code == 200
        with allure.step("Проверить соответствие данных"):
            created_pet = PetSchema.model_validate(response.json())
            assert_pets_equal(created_pet, create_valid_pet)

    @pytest.mark.smoke
    @pytest.mark.parametrize("status", ["available", "pending", "sold"])
    def test_create_pet_with_different_status(self, pet_client: PetClient, create_valid_pet: PetSchema, status: str):
        with allure.step("Отправить запрос на создание питомца с разными валидными статусами"):
            pet = create_valid_pet.model_copy(update={"status": status})
            response = pet_client.create_pet(pet)
        with allure.step("Проверить статус код"):
            assert response.status_code == 200
        with allure.step("Проверить соответствие данных"):
            created_pet = PetSchema.model_validate(response.json())
            assert_pets_equal(created_pet, pet)

    @pytest.mark.smoke
    @pytest.mark.parametrize("pet_id", [999999, 1, 999_999_999])
    def test_create_pet_with_boundary_ids(self, pet_client: PetClient, create_valid_pet: PetSchema, pet_id: int):
        with allure.step("Отправить запрос на создание питомца с разными валидными id"):
            pet = create_valid_pet.model_copy(update={"id": pet_id})
            response = pet_client.create_pet(pet)
        with allure.step("Проверить статус код"):
            assert response.status_code == 200
        with allure.step("Проверить соответствие данных"):
            created_pet = PetSchema.model_validate(response.json())
            assert created_pet.id == pet_id


    def test_create_pet_with_empty_tags(self, pet_client: PetClient, create_valid_pet: PetSchema):
        with allure.step("Отправить запрос на создание питомца с пустым тэгами"):
            pet = create_valid_pet.model_copy(update={"tags": []})
            response = pet_client.create_pet(pet)
        with allure.step("Проверить статус код"):
            assert response.status_code == 200
        with allure.step("Проверить соответствие данных"):
            created_pet = PetSchema.model_validate(response.json())
            assert created_pet.tags == []

    @pytest.mark.parametrize(
        "photos",[
            ["https://example.com/cat1.jpg", "https://example.com/cat2.jpg"],
            ["https://example.com/cat1.jpg", "https://example.com/cat2.jpg", "https://example.com/cat3.jpg"],
            ["https://example.com/cat1.jpg", "https://example.com/cat2.jpg", "https://example.com/cat3.jpg", "https://example.com/cat4.jpg"]
        ]
    )
    def test_create_pet_with_multiple_photo_urls(self, pet_client: PetClient, create_valid_pet: PetSchema, photos):
        with allure.step("Отправить запрос на создание питомца с пустым тэгами"):
            pet = create_valid_pet.model_copy(update={"photoUrls": photos})
            response = pet_client.create_pet(pet)
        with allure.step("Проверить статус код"):
            assert response.status_code == 200
        with allure.step("Проверить соответствие данных"):
            created_pet = PetSchema.model_validate(response.json())
            assert created_pet.photoUrls == photos


@allure.epic("Petstore API")
@allure.feature("Pet")
@allure.story("Проверка работы pydantic на создание питомца")
@pytest.mark.regression
@pytest.mark.negative
class TestCreatePetSchemaValidation:
    """Проверка, что сама pydantic-модель отклоняет невалидные значения до отправки запроса."""

    @pytest.mark.parametrize("bad_status", ["reserved", "", "AVAILABLE", "123"])
    def test_invalid_status_rejected_by_schema(self, bad_status: str):
        with allure.step("Проверка обработки невалидных статусов pydantic-модели"):
            with pytest.raises(ValidationError):
                PetSchema(
                    id=1,
                    category=CategorySchema(id=1, name="Cats"),
                    name="Барсик",
                    photoUrls=["https://example.com/cat.jpg"],
                    tags=[],
                    status = bad_status,
                )

    def test_missing_required_field_rejected_by_schema(self):
        with allure.step("Проверка обработки отсутствия поля в pydantic-модели"):
            with pytest.raises(ValidationError):
                PetSchema(
                    id=1,
                    category=CategorySchema(id=1, name="Cats"),
                    photoUrls=["https://example.com/cat.jpg"],
                    tags=[],
                    status="available",
                    # name отсутствует
                )


@allure.epic("Petstore API")
@allure.feature("Pet")
@allure.story("Негативные запросы на создание питомца")
@pytest.mark.regression
@pytest.mark.negative
@pytest.mark.api
class TestCreatePetApiNegative:
    """Негативные тесты на уровне API — тело запроса собирается как сырой dict,
    в обход pydantic, чтобы отправить заведомо некорректные данные."""

    @pytest.mark.parametrize("missing_field", ["name", "photoUrls"])
    def test_create_pet_missing_required_field(self, pet_client: PetClient, missing_field: str):
        with allure.step(f"Отправить запрос на создание питомца с пропущенным полем: {missing_field}"):
            pet_data = build_pet_data()
            del pet_data[missing_field]
            response = pet_client.post("/pet", json=pet_data)
        with allure.step("Проверить код состояния"):
            assert response.status_code == 400

    def test_create_pet_invalid_status_value(self, pet_client: PetClient):
        with allure.step("Отправить запрос с некорректным статусом"):
            pet_data = build_pet_data(status="reserved")
            response = pet_client.post("/pet", json=pet_data)
        with allure.step("Проврить код состояния"):
            assert response.status_code == 400

    def test_create_pet_invalid_id_type(self, pet_client: PetClient):
        with allure.step("Отправить запрос с невалидном типом данных в id"):
            pet_data = build_pet_data(id="not-a-number")
            response = pet_client.post("/pet", json=pet_data)
        with allure.step("Проверить код состояния"):
            assert response.status_code == 400

    def test_create_pet_empty_body(self, pet_client: PetClient):
        with allure.step("Отправить запрос с пустым телом запроса"):
            response = pet_client.post("/pet", json={})
        with allure.step("Проверить код состояния"):
            assert response.status_code == 400

    @pytest.mark.parametrize("pet_id", [-9999999, 0])
    def test_create_pet_with_incorrect_id(self, pet_client: PetClient, pet_id: int):
        with allure.step("Отправить запрос с невалидным id"):
            pet_data = build_pet_data(id= pet_id)
            response = pet_client.post("/pet", json=pet_data)
        with allure.step("Проверить код состояния"):
            assert response.status_code == 400