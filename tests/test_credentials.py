import pytest
from unittest.mock import patch
from proxypy.credentials import (
    set_proxy_credentials,
    get_proxy_credentials,
    build_authenticated_proxy_url,
    set_default_proxy,
    get_default_proxy,
)


def test_set_and_get_credentials(mocker):
    mock_set = mocker.patch("keyring.set_password")
    mock_get = mocker.patch(
        "keyring.get_password", side_effect=["testuser", "testpass"]
    )

    set_proxy_credentials("http://my.proxy.com:8080", "testuser", "testpass")
    assert mock_set.call_count == 2

    user, pwd = get_proxy_credentials("http://my.proxy.com:8080")
    assert user == "testuser"
    assert pwd == "testpass"
    assert mock_get.call_count == 2


def test_build_authenticated_proxy_url(mocker):
    # Mock credentials retrieval
    mocker.patch(
        "proxypy.credentials.get_proxy_credentials",
        return_value=("user@domain.com", "my:password@123"),
    )

    auth_url = build_authenticated_proxy_url("http://proxy.example.com:8080")

    # Verify url encoding works properly
    assert (
        auth_url
        == "http://user%40domain.com:my%3Apassword%40123@proxy.example.com:8080"
    )


def test_build_authenticated_proxy_url_existing_auth(mocker):
    mocker.patch(
        "proxypy.credentials.get_proxy_credentials", return_value=("user", "pass")
    )
    auth_url = build_authenticated_proxy_url(
        "http://olduser:oldpass@proxy.example.com:8080"
    )

    # Should replace existing credentials
    assert auth_url == "http://user:pass@proxy.example.com:8080"


def test_build_authenticated_proxy_url_no_credentials(mocker):
    # Mock no credentials found
    mocker.patch("proxypy.credentials.get_proxy_credentials", return_value=(None, None))

    auth_url = build_authenticated_proxy_url("http://proxy.example.com:8080")

    # Should return original url
    assert auth_url == "http://proxy.example.com:8080"
