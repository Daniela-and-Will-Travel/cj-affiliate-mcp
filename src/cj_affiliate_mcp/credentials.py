"""Read the CJ token from the current user's Windows vault or launcher."""

import os
import sys

from .resolver import CJError

SERVICE = "cj-affiliate-mcp"
ACCOUNT = "publisher"


def windows_token():
    from keyring.backends.Windows import WinVaultKeyring

    return WinVaultKeyring().get_password(SERVICE, ACCOUNT)


def load_token():
    configured = os.environ.get("CJ_API_TOKEN")
    if configured:
        return configured
    if sys.platform == "win32":
        try:
            saved = windows_token()
        except Exception:
            # Credential-provider errors are kept out of CLI and MCP output.
            raise CJError("Could not read the CJ token from Windows Credential Manager.") from None
        if saved:
            return saved
        raise CJError(f"Add a Windows generic credential named {SERVICE} with username {ACCOUNT}.")
    raise CJError("Make the CJ token available as CJ_API_TOKEN through your local secret manager.")
