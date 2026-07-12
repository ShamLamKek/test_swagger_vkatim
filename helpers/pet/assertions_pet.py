from models import PetSchema


def assert_pets_equal(actual: PetSchema, expected: PetSchema) -> None:
    actual_data = actual.model_dump()
    expected_data = expected.model_dump()
    assert actual_data == expected_data, f"Pets differ:\nactual:   {actual_data}\nexpected: {expected_data}"