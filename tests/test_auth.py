import secrets
import string
import time
from dataclasses import dataclass, field
from uuid import uuid4

import allure
import pytest


PASSWORD_RULE = "Password must meet the following rules: must have at least 6 characters and not greater than 64 characters"
LOGIN_ERROR = "Login was unsuccessful. Please correct the errors and try again.\nThe credentials provided are incorrect"


@dataclass
class SyntheticUser:
    first_name: str
    last_name: str
    email: str
    password: str = field(repr=False)


def make_user(password_length=12):
    alphabet = string.ascii_letters + string.digits
    password = "".join(secrets.choice(alphabet) for _ in range(password_length))
    return SyntheticUser("QA", "Synthetic", f"qa-stage4-{uuid4().hex}@example.invalid", password)


def submit_registration(home, user):
    registration = home.open_registration()
    registration.submit(user.first_name, user.last_name, user.email, user.password, user.password)
    return registration


@pytest.fixture
def registered_user(home):
    user = make_user()
    registration = submit_registration(home, user)
    assert registration.success_message() == "Your registration completed"
    assert home.is_authenticated()
    home.logout()
    assert home.is_guest()
    return user


@allure.title("{case_id} | Registration accepts password boundary length {length}")
@pytest.mark.parametrize(
    "case_id, length",
    [
        pytest.param("TC026", 6, id="TC026-minimum-password"),
        pytest.param("TC027", 64, id="TC027-maximum-password"),
    ],
)
def test_register_valid_boundary(home, case_id, length):
    user = make_user(length)
    registration = submit_registration(home, user)
    assert registration.success_message() == "Your registration completed"
    assert home.is_authenticated()
    assert home.open_account().email() == user.email


@allure.title("{case_id} | Registration rejects password length {length}")
@pytest.mark.parametrize(
    "case_id, length",
    [
        pytest.param("TC028", 5, id="TC028-below-minimum"),
        pytest.param("TC029", 65, id="TC029-above-maximum"),
    ],
)
def test_register_invalid_boundary(home, case_id, length):
    registration = submit_registration(home, make_user(length))
    assert registration.field_error("Password") == PASSWORD_RULE
    assert home.is_guest()


@allure.title("TC030 | Registration rejects an invalid email address")
def test_register_invalid_email(home):
    user = make_user()
    user.email = f"qa-{uuid4().hex}"
    registration = submit_registration(home, user)
    assert registration.field_error("Email") == "Please enter a valid email address."
    assert home.is_guest()


@allure.title("TC031 | Registration validates all required fields")
def test_register_required_fields(home):
    registration = home.open_registration()
    registration.submit("", "", "", "", "")
    assert registration.field_error("FirstName") == "First name is required."
    assert registration.field_error("LastName") == "Last name is required."
    assert registration.field_error("Email") == "Email is required."
    assert registration.field_error("ConfirmPassword") == "Password is required."
    assert home.is_guest()

    user = make_user()
    registration.submit(user.first_name, user.last_name, user.email, "", "")
    assert registration.field_error("ConfirmPassword") == "Password is required."
    assert home.is_guest()
    assert not home.has_authentication_cookie()

    registration.submit(user.first_name, user.last_name, user.email, "", user.password)
    assert registration.field_error("ConfirmPassword") == "The password and confirmation password do not match."
    assert home.is_guest()
    assert not home.has_authentication_cookie()


@allure.title("TC032 | Registration rejects mismatched passwords")
def test_register_password_mismatch(home):
    user = make_user()
    registration = home.open_registration()
    registration.submit(user.first_name, user.last_name, user.email, user.password, user.password + "X")
    assert registration.field_error("ConfirmPassword") == "The password and confirmation password do not match."
    assert home.is_guest()


@allure.title("TC033 | Registration rejects an existing email address")
def test_register_duplicate_email(home, registered_user):
    registration = submit_registration(home, registered_user)
    assert registration.summary_error() == "The specified email already exists"
    assert home.is_guest()


@allure.title("{case_id} | Valid credentials authenticate the registered customer")
@pytest.mark.parametrize(
    "case_id, uppercase_email",
    [
        pytest.param("TC034", False, id="TC034-valid-login"),
        pytest.param("TC035", True, id="TC035-uppercase-email"),
    ],
)
def test_login_valid(home, registered_user, case_id, uppercase_email):
    email = registered_user.email.upper() if uppercase_email else registered_user.email
    home.open_login().submit(email, registered_user.password)
    assert home.is_authenticated()
    assert home.open_account().email() == registered_user.email


@allure.title("{case_id} | Login rejects an invalid password")
@pytest.mark.parametrize(
    "case_id, empty_password",
    [
        pytest.param("TC036", False, id="TC036-wrong-password"),
        pytest.param("TC040", True, id="TC040-empty-password"),
    ],
)
def test_login_invalid_password(home, registered_user, case_id, empty_password):
    password = "" if empty_password else registered_user.password + "X"
    login = home.open_login()
    login.submit(registered_user.email, password)
    assert login.summary_error() == LOGIN_ERROR
    assert home.is_guest()
    assert not home.has_authentication_cookie()


@allure.title("TC037 | Login rejects an unknown email address")
def test_login_unknown_email(home):
    user = make_user()
    login = home.open_login()
    login.submit(user.email, user.password)
    assert login.summary_error() == LOGIN_ERROR
    assert home.is_guest()
    assert not home.has_authentication_cookie()


@allure.title("{case_id} | Login validates the email field")
@pytest.mark.parametrize(
    "case_id, email, expected",
    [
        pytest.param("TC038", "invalid-email", "Please enter a valid email address.", id="TC038-invalid-email"),
        pytest.param("TC039", "", "Please enter your email", id="TC039-empty-email"),
    ],
)
def test_login_email_validation(home, case_id, email, expected):
    login = home.open_login()
    login.submit(email, make_user().password)
    assert login.email_error() == expected
    assert home.is_guest()
    assert not home.has_authentication_cookie()


@allure.title("TC041 | Correct credentials succeed after a failed login")
def test_login_after_failure(home, registered_user):
    login = home.open_login()
    login.submit(registered_user.email, registered_user.password + "X")
    assert login.summary_error() == LOGIN_ERROR
    assert home.is_guest()

    login.submit(registered_user.email, registered_user.password)
    assert home.is_authenticated()
    assert home.open_account().email() == registered_user.email


@allure.title("TC042 | A normal session survives storefront and account navigation")
def test_session_navigation(home, registered_user):
    home.open_login().submit(registered_user.email, registered_user.password)
    assert home.is_authenticated()
    assert home.has_authentication_cookie()
    assert home.authentication_cookie_expiry() is None
    assert home.open_account().email() == registered_user.email

    home.open()
    assert home.is_authenticated()
    assert home.open_account().email() == registered_user.email


@allure.title("TC043 | Logout restores the guest session and removes authentication")
def test_logout(home, registered_user):
    home.open_login().submit(registered_user.email, registered_user.password)
    assert home.is_authenticated()
    assert home.has_authentication_cookie()

    home.logout()
    assert home.is_guest()
    assert not home.has_authentication_cookie()


@allure.title("TC044 | The account page requires authentication after logout")
def test_account_access_after_logout(home, registered_user):
    login = home.open_login()
    login.submit(registered_user.email, registered_user.password)
    account = home.open_account()
    assert account.email() == registered_user.email

    home.logout()
    account.open()
    assert home.is_guest()
    assert login.is_open()
    assert login.return_url() == "/customer/info"
    assert not home.has_authentication_cookie()


@allure.title("TC045 | Remember me creates an authentication cookie with a future expiry")
def test_remember_me(home, registered_user):
    home.open_login().submit(registered_user.email, registered_user.password, remember=True)
    assert home.is_authenticated()
    assert home.has_authentication_cookie()
    expiry = home.authentication_cookie_expiry()
    assert expiry is not None and expiry > time.time()
    assert home.open_account().email() == registered_user.email
