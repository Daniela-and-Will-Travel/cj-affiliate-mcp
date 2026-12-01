"""Command-line interface for the CJ link resolver."""

import argparse
import json
import os
import sys
from dataclasses import asdict

from .credentials import load_token
from .resolver import CJError, LinkSearch, resolve


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination")
    parser.add_argument("--website-id", default=os.environ.get("CJ_WEBSITE_ID", ""))
    parser.add_argument("--advertiser-id")
    parser.add_argument("--advertiser-name")
    parser.add_argument("--link-id")
    parser.add_argument("--token-stdin", action="store_true", help="Read a one-time token from private stdin.")
    args = parser.parse_args()
    try:
        token = (sys.stdin.buffer.readline(4098).decode("ascii").rstrip("\r\n")
                 if args.token_stdin else load_token())
        result = resolve(
            LinkSearch(token), args.destination, args.website_id,
            advertiser_id=args.advertiser_id, advertiser_name=args.advertiser_name,
            link_id=args.link_id,
        )
    except UnicodeDecodeError:
        parser.exit(2, "Supply a valid CJ personal access token.\n")
    except CJError as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps(asdict(result), indent=2))


if __name__ == "__main__":
    main()
