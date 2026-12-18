import pytest
from pydantic import ValidationError

from app.models.user import User, hash_password, verify_password
from app.schemas.base import UserCreate
from app.schemas.user import UserRead


def test_password_hashing_helpers():
    password_hash = hash_password("SecurePass123")

    assert password_hash != "SecurePass123"
    assert verify_password("SecurePass123", password_hash) is True
    assert verify_password("WrongPass123", password_hash) is False


def test_change_password_hashes_new_password_and_rejects_wrong_current_password():
    old_password = "SecurePass123!"
    new_password = "AnotherPass456!"
    user = User(
        username="testuser",
        email="test@example.com",
        first_name="Test",
        last_name="User",
        password=User.hash_password(old_password),
    )
    old_hash = user.password

    user.change_password(old_password, new_password)

    assert user.password != old_hash
    assert user.verify_password(new_password)
    assert not user.verify_password(old_password)
    with pytest.raises(ValueError, match="Current password is incorrect"):
        user.change_password(old_password, "FinalPass789!")


def test_password_update_requires_matching_strong_passwords():
    from app.schemas.user import PasswordUpdate

    PasswordUpdate(
        current_password="SecurePass123!",
        new_password="AnotherPass456!",
        confirm_new_password="AnotherPass456!",
    )
    with pytest.raises(ValidationError, match="do not match"):
        PasswordUpdate(
            current_password="SecurePass123!",
            new_password="AnotherPass456!",
            confirm_new_password="DifferentPass789!",
        )


def test_registration_password_schema_requires_special_character():
    from app.schemas.user import UserCreate as RegistrationUserCreate

    RegistrationUserCreate(
        first_name="Test",
        last_name="User",
        username="testuser",
        email="test@example.com",
        password="SecurePass123!",
        confirm_password="SecurePass123!",
    )
    with pytest.raises(ValidationError, match="special character"):
        RegistrationUserCreate(
            first_name="Test",
            last_name="User",
            username="testuser",
            email="test@example.com",
            password="SecurePass123",
            confirm_password="SecurePass123",
        )


def test_user_model_password_hash_and_alias():
    user = User(
        username="testuser",
        email="test@example.com",
        password_hash=User.hash_password("SecurePass123"),
    )

    assert user.verify_password("SecurePass123") is True
    assert user.verify_password("WrongPass123") is False
    assert user.password == user.password_hash


def test_user_create_validates_email_and_password():
    user = UserCreate(
        first_name="Test",
        last_name="User",
        username="testuser",
        email="test@example.com",
        password="SecurePass123",
    )
    assert str(user.email) == "test@example.com"

    with pytest.raises(ValidationError):
        UserCreate(
            first_name="Test",
            last_name="User",
            username="testuser",
            email="invalid",
            password="SecurePass123",
        )


def test_user_read_excludes_password():
    fields = UserRead.model_fields

    assert "password" not in fields
    assert "password_hash" not in fields
