# tests/e2e/test_e2e.py

import pytest  # Import the pytest framework for writing and running tests
from playwright.sync_api import expect
from uuid import uuid4
import requests

# The following decorators and functions define E2E tests for the FastAPI calculator application.

@pytest.mark.e2e
def test_homepage_offers_only_login_and_register(page, fastapi_server):
    page.goto(fastapi_server)

    account_navigation = page.get_by_role("navigation", name="Account")
    expect(account_navigation.get_by_role("link", name="Login")).to_have_attribute(
        "href", f"{fastapi_server.rstrip('/')}/login"
    )
    expect(account_navigation.get_by_role("link", name="Register")).to_have_attribute(
        "href", f"{fastapi_server.rstrip('/')}/register"
    )
    expect(account_navigation.get_by_role("link")).to_have_count(2)


def register_and_login(page, fastapi_server):
    suffix = uuid4().hex[:10]
    username = f"calculator_{suffix}"
    password = "SecurePass123!"

    page.goto(f"{fastapi_server.rstrip('/')}/register")
    page.fill("#username", username)
    page.fill("#email", f"{username}@example.com")
    page.fill("#first_name", "Calculator")
    page.fill("#last_name", "Test")
    page.fill("#password", password)
    page.fill("#confirm_password", password)
    page.locator('#registrationForm button[type="submit"]').click()
    page.wait_for_url("**/login")

    page.fill("#username", username)
    page.fill("#password", password)
    page.locator('#loginForm button[type="submit"]').click()
    page.wait_for_url("**/dashboard")

@pytest.mark.e2e
def test_calculator_add(page, fastapi_server):
    register_and_login(page, fastapi_server)
    page.fill("#calcInputs", "10, 5")
    page.locator('#calculationForm button[type="submit"]').click()

    expect(page.locator("#successMessage")).to_have_text("Calculation complete: 15")

@pytest.mark.e2e
def test_calculator_divide_by_zero(page, fastapi_server):
    register_and_login(page, fastapi_server)
    page.select_option("#calcType", "division")
    page.fill("#calcInputs", "10, 0")
    page.locator('#calculationForm button[type="submit"]').click()

    expect(page.locator("#errorMessage")).to_contain_text("Cannot divide by zero")


@pytest.mark.e2e
def test_profile_password_change_and_relogin(page, fastapi_server):
    base_url = fastapi_server.rstrip("/")
    suffix = uuid4().hex[:10]
    original_username = f"profile_{suffix}"
    updated_username = f"updated_{suffix}"
    old_password = "SecurePass123!"
    new_password = "AnotherPass456!"
    user_data = {
        "first_name": "Profile",
        "last_name": "Test",
        "email": f"profile_{suffix}@example.com",
        "username": original_username,
        "password": old_password,
        "confirm_password": old_password,
    }

    page.goto(f"{base_url}/register")
    page.fill("#username", original_username)
    page.fill("#email", user_data["email"])
    page.fill("#first_name", user_data["first_name"])
    page.fill("#last_name", user_data["last_name"])
    page.fill("#password", "SecurePass123")
    page.fill("#confirm_password", "SecurePass123")
    page.locator('#registrationForm button[type="submit"]').click()
    expect(page.locator("#errorMessage")).to_have_text("Password needs a special character.")

    page.fill("#password", old_password)
    page.fill("#confirm_password", old_password)
    page.locator('#registrationForm button[type="submit"]').click()
    page.wait_for_url("**/login")

    page.fill("#username", original_username)
    page.fill("#password", old_password)
    page.locator('#loginForm button[type="submit"]').click()
    page.wait_for_url("**/dashboard")

    page.get_by_role("link", name="Profile").click()
    page.wait_for_url("**/profile")
    expect(page.get_by_role("heading", name="Profile settings")).to_be_visible()
    page.fill("#profileUsername", updated_username)
    page.fill("#profileEmail", f"updated_{suffix}@example.com")
    page.locator('#profileForm button[type="submit"]').click()
    expect(page.locator("#profileMessage")).to_have_text("Profile updated successfully")

    page.fill("#currentPassword", old_password)
    page.fill("#newPassword", new_password)
    page.fill("#confirmNewPassword", new_password)
    page.locator('#passwordForm button[type="submit"]').click()
    page.wait_for_url("**/login?password_changed=1")
    expect(page.locator("#successMessage")).to_contain_text("Password changed successfully")

    old_login = requests.post(
        f"{base_url}/auth/login",
        json={"username": updated_username, "password": old_password},
    )
    assert old_login.status_code == 401

    page.fill("#username", updated_username)
    page.fill("#password", new_password)
    page.locator('#loginForm button[type="submit"]').click()
    page.wait_for_url("**/dashboard")
    expect(page.locator("#layoutUserWelcome")).to_contain_text(updated_username)


@pytest.mark.e2e
def test_dashboard_usage_summary_updates_after_calculations(page, fastapi_server):
    suffix = uuid4().hex[:10]
    username = f"stats_{suffix}"
    password = "SecurePass123!"

    page.goto(f"{fastapi_server.rstrip('/')}/register")
    page.fill("#username", username)
    page.fill("#email", f"{username}@example.com")
    page.fill("#first_name", "Stats")
    page.fill("#last_name", "Test")
    page.fill("#password", password)
    page.fill("#confirm_password", password)
    page.locator('#registrationForm button[type="submit"]').click()
    page.wait_for_url("**/login")

    page.fill("#username", username)
    page.fill("#password", password)
    page.locator('#loginForm button[type="submit"]').click()
    page.wait_for_url("**/dashboard")

    expect(page.locator("#totalCalculations")).to_have_text("0")
    expect(page.locator("#averageOperands")).to_have_text("0.00")

    page.fill("#calcInputs", "4, 6")
    page.locator('#calculationForm button[type="submit"]').click()
    expect(page.locator("#totalCalculations")).to_have_text("1")
    expect(page.locator("#averageOperands")).to_have_text("2.00")

    page.select_option("#calcType", "multiplication")
    page.fill("#calcInputs", "2, 3, 4")
    page.locator('#calculationForm button[type="submit"]').click()
    expect(page.locator("#totalCalculations")).to_have_text("2")
    expect(page.locator("#averageOperands")).to_have_text("2.50")
