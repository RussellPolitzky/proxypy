import os
from contextlib import contextmanager
from .credentials import (
    build_authenticated_proxy_url,
    prompt_and_store_credentials,
    get_default_proxy,
)


@contextmanager
def proxy_context():
    """Context manager to temporarily set HTTP_PROXY and HTTPS_PROXY."""

    # Check if we have a default proxy, if not prompt
    if not get_default_proxy():
        prompt_and_store_credentials()

    auth_proxy_url = build_authenticated_proxy_url()

    # Save original settings
    old_http = os.environ.get("HTTP_PROXY")
    old_https = os.environ.get("HTTPS_PROXY")
    old_http_lower = os.environ.get("http_proxy")
    old_https_lower = os.environ.get("https_proxy")

    # Set new proxy
    if auth_proxy_url:
        os.environ["HTTP_PROXY"] = auth_proxy_url
        os.environ["HTTPS_PROXY"] = auth_proxy_url
        os.environ["http_proxy"] = auth_proxy_url
        os.environ["https_proxy"] = auth_proxy_url

    try:
        yield
    finally:
        # Restore or remove
        if old_http is not None:
            os.environ["HTTP_PROXY"] = old_http
        else:
            os.environ.pop("HTTP_PROXY", None)

        if old_https is not None:
            os.environ["HTTPS_PROXY"] = old_https
        else:
            os.environ.pop("HTTPS_PROXY", None)

        if old_http_lower is not None:
            os.environ["http_proxy"] = old_http_lower
        else:
            os.environ.pop("http_proxy", None)

        if old_https_lower is not None:
            os.environ["https_proxy"] = old_https_lower
        else:
            os.environ.pop("https_proxy", None)
