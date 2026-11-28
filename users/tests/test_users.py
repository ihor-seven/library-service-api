import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from conftest import PASSWORD

CREATE_URL = reverse("users:create")
TOKEN_URL = reverse("users:token_obtain_pair")
REFRESH_URL = reverse("users:token_refresh")
ME_URL = reverse("users:manage")

User = get_user_model()


def get_tokens(api_client, email, password=PASSWORD):
    return api_client.post(TOKEN_URL, {"email": email, "password": password})


# ---------- registration ----------


@pytest.mark.django_db
def test_register_user(api_client):
    payload = {"email": "new@example.com", "password": PASSWORD}

    response = api_client.post(CREATE_URL, payload)

    assert response.status_code == 201
    assert response.data["email"] == "new@example.com"
    assert "password" not in response.data
    user = User.objects.get(email="new@example.com")
    assert user.check_password(PASSWORD)
    assert user.password != PASSWORD
    assert user.is_staff is False


@pytest.mark.django_db
def test_register_cannot_set_is_staff(api_client):
    payload = {"email": "new@example.com", "password": PASSWORD, "is_staff": True}

    response = api_client.post(CREATE_URL, payload)

    assert response.status_code == 201
    assert User.objects.get(email="new@example.com").is_staff is False


def test_register_duplicate_email_returns_400(api_client, user):
    response = api_client.post(CREATE_URL, {"email": user.email, "password": PASSWORD})

    assert response.status_code == 400


@pytest.mark.django_db
@pytest.mark.parametrize(
    "payload",
    [
        {"email": "not-an-email", "password": PASSWORD},
        {"email": "new@example.com", "password": "123"},
        {"email": "new@example.com", "password": "12345678"},
        {"email": "new@example.com"},
        {"password": PASSWORD},
    ],
)
def test_register_with_invalid_data_returns_400(api_client, payload):
    response = api_client.post(CREATE_URL, payload)

    assert response.status_code == 400
    assert User.objects.count() == 0


# ---------- JWT ----------


def test_get_tokens(api_client, user):
    response = get_tokens(api_client, user.email)

    assert response.status_code == 200
    assert "access" in response.data
    assert "refresh" in response.data


def test_get_tokens_with_wrong_password_returns_401(api_client, user):
    response = get_tokens(api_client, user.email, "Wrong1234!")

    assert response.status_code == 401


@pytest.mark.django_db
def test_get_tokens_for_unknown_user_returns_401(api_client):
    response = get_tokens(api_client, "nobody@example.com")

    assert response.status_code == 401


def test_refresh_token(api_client, user):
    refresh = get_tokens(api_client, user.email).data["refresh"]

    response = api_client.post(REFRESH_URL, {"refresh": refresh})

    assert response.status_code == 200
    assert "access" in response.data


@pytest.mark.django_db
def test_refresh_with_invalid_token_returns_401(api_client):
    response = api_client.post(REFRESH_URL, {"refresh": "garbage"})

    assert response.status_code == 401


@pytest.mark.django_db
def test_full_flow_register_login_and_read_profile(api_client):
    api_client.post(CREATE_URL, {"email": "flow@example.com", "password": PASSWORD})
    access = get_tokens(api_client, "flow@example.com").data["access"]

    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
    response = api_client.get(ME_URL)

    assert response.status_code == 200
    assert response.data["email"] == "flow@example.com"


# ---------- profile ----------


@pytest.mark.django_db
def test_me_requires_authentication(api_client):
    response = api_client.get(ME_URL)

    assert response.status_code == 401


def test_get_profile(auth_client, user):
    response = auth_client.get(ME_URL)

    assert response.status_code == 200
    assert response.data["id"] == user.id
    assert response.data["email"] == user.email
    assert "password" not in response.data


def test_patch_profile(auth_client, user):
    response = auth_client.patch(ME_URL, {"first_name": "Ihor"})

    assert response.status_code == 200
    user.refresh_from_db()
    assert user.first_name == "Ihor"


def test_put_profile_without_password_keeps_password(auth_client, user):
    payload = {"email": user.email, "first_name": "Ihor", "last_name": "K"}

    response = auth_client.put(ME_URL, payload)

    assert response.status_code == 200
    user.refresh_from_db()
    assert user.last_name == "K"
    assert user.check_password(PASSWORD)


def test_change_password_through_profile(api_client, auth_client, user):
    new_password = "NewPass5678?"

    response = auth_client.patch(ME_URL, {"password": new_password})

    assert response.status_code == 200
    assert get_tokens(api_client, user.email, new_password).status_code == 200
    assert get_tokens(api_client, user.email, PASSWORD).status_code == 401


def test_weak_password_in_profile_returns_400(auth_client):
    response = auth_client.patch(ME_URL, {"password": "123"})

    assert response.status_code == 400


def test_user_cannot_make_themselves_staff(auth_client, user):
    response = auth_client.patch(ME_URL, {"is_staff": True})

    assert response.status_code == 200
    user.refresh_from_db()
    assert user.is_staff is False


def test_profile_cannot_use_email_of_another_user(auth_client, user, staff_user):
    response = auth_client.patch(ME_URL, {"email": staff_user.email})

    assert response.status_code == 400


# ---------- model and manager ----------


@pytest.mark.django_db
def test_create_user_without_email_raises_error():
    with pytest.raises(ValueError):
        User.objects.create_user(email="", password=PASSWORD)


@pytest.mark.django_db
def test_create_superuser():
    admin = User.objects.create_superuser(email="root@example.com", password=PASSWORD)

    assert admin.is_staff is True
    assert admin.is_superuser is True
    assert str(admin) == "root@example.com"
