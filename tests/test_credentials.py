import unittest
from unittest.mock import patch

from cj_affiliate_mcp.credentials import ACCOUNT, SERVICE, load_token, windows_token
from cj_affiliate_mcp.resolver import CJError


class CredentialTests(unittest.TestCase):
    @patch("cj_affiliate_mcp.credentials.windows_token", return_value="stored-fixture")
    @patch("cj_affiliate_mcp.credentials.sys.platform", "win32")
    def test_uses_windows_vault_when_no_environment_token(self, loader):
        with patch.dict("cj_affiliate_mcp.credentials.os.environ", {}, clear=True):
            self.assertEqual(load_token(), "stored-fixture")
        loader.assert_called_once_with()

    @patch("cj_affiliate_mcp.credentials.windows_token")
    def test_existing_launcher_token_takes_precedence(self, loader):
        with patch.dict("cj_affiliate_mcp.credentials.os.environ", {"CJ_API_TOKEN": "launcher-fixture"}):
            self.assertEqual(load_token(), "launcher-fixture")
        loader.assert_not_called()

    @patch("cj_affiliate_mcp.credentials.windows_token", return_value=None)
    @patch("cj_affiliate_mcp.credentials.sys.platform", "win32")
    def test_missing_windows_token_names_only_the_vault_fields(self, loader):
        with patch.dict("cj_affiliate_mcp.credentials.os.environ", {}, clear=True):
            with self.assertRaisesRegex(CJError, "cj-affiliate-mcp.*publisher"):
                load_token()

    @patch("cj_affiliate_mcp.credentials.sys.platform", "win32")
    @patch("cj_affiliate_mcp.credentials.windows_token", side_effect=OSError("opaque provider data"))
    def test_provider_errors_are_redacted(self, loader):
        with patch.dict("cj_affiliate_mcp.credentials.os.environ", {}, clear=True):
            with self.assertRaisesRegex(CJError, r"^Could not read the CJ token from Windows Credential Manager\.$"):
                load_token()

    @unittest.skipUnless(__import__("sys").platform == "win32", "Windows Credential Manager")
    def test_uses_the_windows_generic_credential(self):
        with patch("keyring.backends.Windows.WinVaultKeyring.get_password", return_value="fixture") as get:
            self.assertEqual(windows_token(), "fixture")
        get.assert_called_once_with(SERVICE, ACCOUNT)
