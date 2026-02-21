from .credentials import (
    set_proxy_credentials,
    remove_proxy_credentials,
    set_default_proxy,
    get_default_proxy,
    prompt_and_store_credentials,
)
from .context import proxy_context

__all__ = [
    "proxy_context",
    "set_proxy_credentials",
    "remove_proxy_credentials",
    "set_default_proxy",
    "get_default_proxy",
    "prompt_and_store_credentials",
]


def hello() -> str:
    return "Hello from proxypy!"
