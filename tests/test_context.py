import os
from proxypy.context import proxy_context


def test_proxy_context_restores_env(mocker):
    # Setup mocks
    mocker.patch(
        "proxypy.context.get_default_proxy", return_value="http://proxy.com:8080"
    )
    mocker.patch(
        "proxypy.context.build_authenticated_proxy_url",
        return_value="http://user:pass@proxy.com:8080",
    )

    # Save original env
    original_env = {}
    for var in ["HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"]:
        original_env[var] = os.environ.get(var)
        if var in os.environ:
            del os.environ[var]

    with proxy_context():
        # Check all are set
        for var in ["HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"]:
            assert os.environ.get(var) == "http://user:pass@proxy.com:8080"

    # Check all are removed
    for var in ["HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"]:
        assert var not in os.environ

    # Restore original env
    for var, val in original_env.items():
        if val is not None:
            os.environ[var] = val


def test_proxy_context_preserves_existing_env(mocker):
    # Setup mocks
    mocker.patch(
        "proxypy.context.get_default_proxy", return_value="http://proxy.com:8080"
    )
    mocker.patch(
        "proxypy.context.build_authenticated_proxy_url",
        return_value="http://user:pass@proxy.com:8080",
    )

    # Force initial state (using only uppercase to avert Windows case-insensitivity issues)
    original_env = {}
    for var in ["HTTP_PROXY", "HTTPS_PROXY"]:
        original_env[var] = os.environ.get(var)
        os.environ[var] = f"http://original_{var}:8080"

    with proxy_context():
        # Inside context, both forms should be set
        for var in ["HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"]:
            assert os.environ.get(var) == "http://user:pass@proxy.com:8080"

    # Outside context, they should be restored
    for var in ["HTTP_PROXY", "HTTPS_PROXY"]:
        assert os.environ.get(var) == f"http://original_{var}:8080"

    # Restore original env
    for var, val in original_env.items():
        if val is not None:
            os.environ[var] = val
        else:
            del os.environ[var]


def test_proxy_context_triggers_prompt_if_no_default(mocker):
    # Start with no default proxy
    mocker.patch("proxypy.context.get_default_proxy", return_value=None)
    mock_prompt = mocker.patch("proxypy.context.prompt_and_store_credentials")
    mocker.patch("proxypy.context.build_authenticated_proxy_url", return_value=None)

    with proxy_context():
        mock_prompt.assert_called_once()
