import keyring
import getpass
import urllib.parse
import urllib.request
from typing import Optional

PROXY_SYSTEM = "proxypy"
DEFAULT_PROXY_KEY = "proxypy_default_url"

def set_proxy_credentials(proxy_url: str, username: str, password: str, proxy_system: str = PROXY_SYSTEM):
    """Saves the proxy username and password in the keyring for the given proxy URL."""
    keyring.set_password(proxy_system, f"{proxy_url}:username", username)
    keyring.set_password(proxy_system, f"{proxy_url}:password", password)

def get_proxy_credentials(proxy_url: str, proxy_system: str = PROXY_SYSTEM) -> tuple[Optional[str], Optional[str]]:
    """Retrieves the username and password from the keyring."""
    username = keyring.get_password(proxy_system, f"{proxy_url}:username")
    password = keyring.get_password(proxy_system, f"{proxy_url}:password")
    return username, password

def remove_proxy_credentials(proxy_url: str, proxy_system: str = PROXY_SYSTEM):
    """Removes the credentials from the keyring."""
    try:
        keyring.delete_password(proxy_system, f"{proxy_url}:username")
        keyring.delete_password(proxy_system, f"{proxy_url}:password")
    except keyring.errors.PasswordDeleteError:
        pass

def set_default_proxy(proxy_url: str, proxy_system: str = PROXY_SYSTEM):
    """Sets the default proxy URL for the system."""
    keyring.set_password(proxy_system, DEFAULT_PROXY_KEY, proxy_url)

def get_default_proxy(proxy_system: str = PROXY_SYSTEM) -> Optional[str]:
    """Retrieves the default proxy URL."""
    return keyring.get_password(proxy_system, DEFAULT_PROXY_KEY)

def build_authenticated_proxy_url(proxy_url: Optional[str] = None) -> Optional[str]:
    """Retrieves credentials for the URL, URL-encodes them, and returns an authenticated URL."""
    if not proxy_url:
        proxy_url = get_default_proxy()
    if not proxy_url:
        return None

    username, password = get_proxy_credentials(proxy_url)
    if username is None or password is None:
        return proxy_url # No credentials stored, just return the base url

    parsed = urllib.parse.urlparse(proxy_url)
    # Rebuild URL with encoded credentials
    encoded_user = urllib.parse.quote(username, safe='')
    encoded_pass = urllib.parse.quote(password, safe='')
    
    auth_netloc = f"{encoded_user}:{encoded_pass}@{parsed.netloc}"
    # If the netloc already had credentials, replace them
    if '@' in parsed.netloc:
        auth_netloc = f"{encoded_user}:{encoded_pass}@{parsed.netloc.split('@', 1)[1]}"

    return urllib.parse.urlunparse((parsed.scheme, auth_netloc, parsed.path, parsed.params, parsed.query, parsed.fragment))

def verify_proxy(proxy_url: str) -> bool:
    """Makes a test request to httpbin.org/ip using the provided authenticated proxy URL to ensure it works."""
    proxy_handler = urllib.request.ProxyHandler({'http': proxy_url, 'https': proxy_url})
    opener = urllib.request.build_opener(proxy_handler)
    try:
        response = opener.open('http://httpbin.org/ip', timeout=5)
        return response.getcode() == 200
    except Exception:
        return False

def prompt_and_store_credentials():
    """Securely prompts the user for proxy details, validates them, and stores them if valid."""
    while True:
        print("\n--- ProxyPy Configuration ---")
        proxy_url = input("Enter Proxy URL (e.g., http://proxy.example.com:8080): ").strip()
        username = input("Enter Proxy Username: ").strip()
        password = getpass.getpass("Enter Proxy Password: ")

        # Temporarily store to test, or just test memory
        # Rather than storing first, we build the authenticated string in memory for the test
        parsed = urllib.parse.urlparse(proxy_url)
        encoded_user = urllib.parse.quote(username, safe='')
        encoded_pass = urllib.parse.quote(password, safe='')
        auth_netloc = f"{encoded_user}:{encoded_pass}@{parsed.netloc}"
        if '@' in parsed.netloc:
            auth_netloc = f"{encoded_user}:{encoded_pass}@{parsed.netloc.split('@', 1)[1]}"
        test_url = urllib.parse.urlunparse((parsed.scheme, auth_netloc, parsed.path, parsed.params, parsed.query, parsed.fragment))

        print(f"Verifying proxy {proxy_url}...")
        if verify_proxy(test_url):
            print("Proxy verified successfully. Saving credentials...")
            set_default_proxy(proxy_url)
            set_proxy_credentials(proxy_url, username, password)
            break
        else:
            print("Failed to connect using the provided proxy details. Please try again.")
