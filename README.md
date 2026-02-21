# ProxyPy

`proxypy` is a Python package that provides tools to manage proxy settings and credentials securely using the operating system keyring. It is the Python equivalent of the `proxyr` package.

## Features

- **Secure Credential Storage:** Uses the OS `keyring` to store your proxy username and password, protecting them from being hard-coded in scripts.
- **Interactive Configuration:** If credentials are not set, `proxypy` will securely prompt you for them, validate them, and store them for future use.
- **Context Manager:** Easily make authenticated requests through your proxy using the `proxy_context` context manager. It manages environment variables temporarily and restores them cleanly.

## Installation

Requirements: Python 3.8+

Since this is a local package, you can install it into another project using `uv` by providing the absolute path to this folder. For example:

```bash
uv add "/path/to/proxypy"
```

*(Or install via `pip` as an editable package if preferred: `pip install -e "/path/to/proxypy"`)*

When you pass a local path, the package manager reads the `pyproject.toml` from that folder, resolves its required dependencies (like `keyring`), and installs a link to your local package into the new project's virtual environment. This means any changes you make in `proxypy` immediately affect the dependent project without needing to reinstall it!

## Usage

### The `proxy_context` Provider

The simplest way to use `proxypy` is via the `proxy_context` context manager. It temporarily sets the `HTTP_PROXY`, `HTTPS_PROXY`, `http_proxy`, and `https_proxy` environment variables with your URL-encoded credentials securely injected. Any library reading from the environment (e.g., `urllib.request`, `requests`) will use them.

If you haven't stored credentials yet, `proxy_context` will pause and prompt you to enter them securely in the console.

```python
import urllib.request
from proxypy import proxy_context

# Any library reading from os.environ will see the proxy here
with proxy_context():
    # If credentials are not found in the keyring, you will be prompted securely.
    # The environment variables are safely managed and restored afterwards.
    response = urllib.request.urlopen('https://httpbin.org/ip')
    print(response.read().decode('utf-8'))

# The proxy environment variables are restored to their original state
```

### Manual Credential Management

You can also manage your stored proxy credentials programmatically if desired:

```python
from proxypy import set_proxy_credentials, set_default_proxy, remove_proxy_credentials

proxy_url = "http://my.proxy.com:8080"

# Set the default proxy to use
set_default_proxy(proxy_url)

# Save credentials to the OS keyring
set_proxy_credentials(proxy_url, "my_username", "my_password")

# Remove credentials if needed
# remove_proxy_credentials(proxy_url)
```

**Security Warning**: Never hard-code your username and password in scripts. Run `set_proxy_credentials` interactively just once, or let `proxy_context` prompt you!

## Development

Use `uv` for dependency management:

```bash
uv sync
uv run pytest tests/
```
