# tests/e2e/test_e2e.py

import pytest  # Import the pytest framework for writing and running tests
from playwright.sync_api import expect
from uuid import uuid4
import requests

# The following decorators and functions define E2E tests for the FastAPI calculator application.

@pytest.mark.e2e
def test_hello_world(page, fastapi_server):
    """
    Test that the homepage displays "Hello World".

    This test verifies that when a user navigates to the homepage of the application,
    the main header (`<h1>`) correctly displays the text "Hello World". This ensures
    that the server is running and serving the correct template.
    """
    # Navigate the browser to the homepage URL of the FastAPI application.
    page.goto(f'{fastapi_server}/')
    
    # Use an assertion to check that the text within the first <h1> tag is exactly "Hello World".
    # If the text does not match, the test will fail.
    assert page.inner_text('h1') == 'Hello World'

@pytest.mark.e2e
def test_calculator_add(page, fastapi_server):
    """
    Test the addition functionality of the calculator.

    This test simulates a user performing an addition operation using the calculator
    on the frontend. It fills in two numbers, clicks the "Add" button, and verifies
    that the result displayed is correct.
    """
    # Navigate the browser to the homepage URL of the FastAPI application.
    page.goto(f'{fastapi_server}/')
    
    # Fill in the first number input field (with id 'a') with the value '10'.
    page.fill('#a', '10')
    
    # Fill in the second number input field (with id 'b') with the value '5'.
    page.fill('#b', '5')
    
    # Click the button that has the exact text "Add". This triggers the addition operation.
    page.click('button:text("Add")')
    
    # Use an assertion to check that the text within the result div (with id 'result') is exactly "Result: 15".
    # This verifies that the addition operation was performed correctly and the result is displayed as expected.
    expect(page.locator('#result')).to_have_text('Result: 15')

@pytest.mark.e2e
def test_calculator_divide_by_zero(page, fastapi_server):
    """
    Test the divide by zero functionality of the calculator.

    This test simulates a user attempting to divide a number by zero using the calculator.
    It fills in the numbers, clicks the "Divide" button, and verifies that the appropriate
    error message is displayed. This ensures that the application correctly handles invalid
    operations and provides meaningful feedback to the user.
    """
    # Navigate the browser to the homepage URL of the FastAPI application.
    page.goto(f'{fastapi_server}/')
    
    # Fill in the first number input field (with id 'a') with the value '10'.
    page.fill('#a', '10')
    
    # Fill in the second number input field (with id 'b') with the value '0', attempting to divide by zero.
    page.fill('#b', '0')
    
    # Click the button that has the exact text "Divide". This triggers the division operation.
    page.click('button:text("Divide")')
    
    # Use an assertion to check that the text within the result div (with id 'result') is exactly
    # "Error: Cannot divide by zero!". This verifies that the application handles division by zero
    # gracefully and displays the correct error message to the user.
    expect(page.locator('#result')).to_have_text('Error: Cannot divide by zero!')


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
