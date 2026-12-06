import pytest
from main3 import validate_password


@pytest.mark.parametrize(
    "password",
    [
        "Password1",
        "PASSWORD1",
        "ABCDEFGH4",
    ],
)
def test_valid(password):
    assert validate_password(password) is True


@pytest.mark.parametrize(
    "password",
    [
        12345678,
        None,
        [],
        {},
        123.456,
        False,
        (),
    ],
)
def test_invalid_type(password):
    with pytest.raises(TypeError):
        validate_password(password)


@pytest.mark.parametrize(
    "password",
    [
        "Pass1",
        "pass1",
        "PASSWORD",
        "1234567",
    ],
)
def test_invalid_length(password):
    assert validate_password(password) is False


@pytest.mark.parametrize(
    "password",
    [
        "Password",
        "NoDigitsHere",
    ],
)
def test_no_digit(password):
    assert validate_password(password) is False


@pytest.mark.parametrize(
    "password",
    ["password1", "lowercase1", "nouppercase1", "alllowercase1"],
)
def test_no_uppercase(password):
    assert validate_password(password) is False


def test_empty_string():
    assert validate_password("") is False


@pytest.mark.parametrize(
    "password",
    [
        "Password1!",
        "P@ssw0rd",
        "MySecure#Password123",
    ],
)
def test_special_characters(password):
    assert validate_password(password) is True


@pytest.mark.parametrize(
    "password",
    [
        "A1b2C3d4",
        "A1b2C3d!",
        "Thereis8",
    ],
)
def test_boundary_valid_length(password):
    assert validate_password(password) is True
