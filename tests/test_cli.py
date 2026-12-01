import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from cj_affiliate_mcp.cli import main
from test_resolver import BASE, FixtureSearch, PID, TARGET


class CLITests(unittest.TestCase):
    def test_article_destination_via_cli(self):
        stdout = io.StringIO()
        with patch.object(sys, "argv", ["cj-affiliate", TARGET, "--website-id", PID, "--link-id", "321"]), \
                patch("cj_affiliate_mcp.cli.LinkSearch", return_value=FixtureSearch([BASE])), \
                patch("cj_affiliate_mcp.cli.load_token", return_value="fixture"), \
                redirect_stdout(stdout):
            main()
        info = json.loads(stdout.getvalue())
        self.assertEqual(info["status"], "resolved")
        self.assertEqual(info["destination"], TARGET)
        self.assertIn(f"click-{PID}-321", info["tracking_url"])
