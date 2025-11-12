import argparse
import glob
import json
import logging
import os
import sys

from .exceptions import DeadTokenError
from .models import AOCD_CONFIG_DIR
from .utils import _ensure_intermediate_dirs
from .utils import colored
from .utils import get_owner


log: logging.Logger = logging.getLogger(__name__)


def get_working_tokens() ->dict[str, str]:
    """Check browser cookie storage for session tokens from .adventofcode.com domain."""
    working = {}
    # Common browser cookie locations
    cookie_locations = [
        # Chrome/Chromium/Edge on Linux
        os.path.expanduser("~/.config/google-chrome/Default/Cookies"),
        os.path.expanduser("~/.config/chromium/Default/Cookies"),
        os.path.expanduser("~/.config/microsoft-edge/Default/Cookies"),
        # Firefox on Linux
        os.path.expanduser("~/.mozilla/firefox/*/cookies.sqlite"),
        # Chrome/Edge on macOS
        os.path.expanduser("~/Library/Application Support/Google/Chrome/Default/Cookies"),
        os.path.expanduser("~/Library/Application Support/Microsoft Edge/Default/Cookies"),
        # Firefox on macOS
        os.path.expanduser("~/Library/Application Support/Firefox/Profiles/*/cookies.sqlite"),
        # Chrome/Edge on Windows
        os.path.expanduser("~/AppData/Local/Google/Chrome/User Data/Default/Cookies"),
        os.path.expanduser("~/AppData/Local/Microsoft/Edge/User Data/Default/Cookies"),
        # Firefox on Windows
        os.path.expanduser("~/AppData/Roaming/Mozilla/Firefox/Profiles/*/cookies.sqlite"),
    ]
    
    for pattern in cookie_locations:
        for cookie_file in glob.glob(pattern):
            try:
                # Try to read the cookie file as text (simplified approach)
                with open(cookie_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    # Look for session cookie pattern
                    if 'adventofcode.com' in content and 'session' in content.lower():
                        # Extract the session token (simplified)
                        start = content.find('session=')
                        if start != -1:
                            start += len('session=')
                            end = content.find(';', start)
                            if end == -1:
                                end = content.find('\n', start)
                                if end == -1:
                                    end = len(content)
                            token = content[start:end].strip()
                            if token:
                                working[token] = f"browser cookie from {cookie_file}"
            except (IOError, PermissionError):
                continue
    
    return working


def scrape_session_tokens() -> None:
    """Scrape AoC session tokens from your browser's cookie storage."""
    aocd_token_path = AOCD_CONFIG_DIR / "token"
    aocd_tokens_path = AOCD_CONFIG_DIR / "tokens.json"

    parser = argparse.ArgumentParser(description=scrape_session_tokens.__doc__)
    parser.add_argument(
        "-v",
        "--verbose",
        action="count",
        help="increased logging (may be specified multiple)",
    )
    parser.add_argument(
        "-c",
        "--check",
        nargs="?",
        help="check existing token(s) and exit",
        const=True,
    )
    args = parser.parse_args()

    if args.verbose is None:
        log_level = logging.WARNING
    elif args.verbose == 1:
        log_level = logging.INFO
    else:
        log_level = logging.DEBUG
    logging.basicConfig(level=log_level)
    log.debug("called with %r", args)

    if args.check is not None:
        if args.check is True:
            tokens = {}
            if os.environ.get("AOC_SESSION"):
                tokens["AOC_SESSION"] = os.environ["AOC_SESSION"]
            if aocd_token_path.is_file():
                txt = aocd_token_path.read_text(encoding="utf-8").strip()
                if txt:
                    tokens[aocd_token_path] = txt.split()[0]
            if aocd_tokens_path.is_file():
                tokens.update(json.loads(aocd_tokens_path.read_text(encoding="utf-8")))
        else:
            tokens = {"CLI": args.check}
        if not tokens:
            sys.exit("no existing tokens found")
        log.debug("%d tokens to check", len(tokens))
        for name, token in tokens.items():
            try:
                owner = get_owner(token)
            except DeadTokenError:
                print(colored(f"{token} ({name}) is dead", color="red"))
            else:
                print(f"{token} ({name}) is alive")
                if name != owner:
                    log.info(f"{token} ({name}) is owned by {owner}")
        sys.exit(0)

    working = get_working_tokens()
    if not working:
        sys.exit("could not find any working tokens in browser cookies, sorry :(")

    log.debug("found %d live tokens", len(working))
    for token, auth_source in working.items():
        print(f"{token} <- {auth_source}")

    if "AOC_SESSION" not in os.environ:
        if not aocd_token_path.is_file():
            if len(working) == 1:
                [(token, auth_source)] = working.items()
                _ensure_intermediate_dirs(aocd_token_path)
                aocd_token_path.write_text(token, encoding="utf-8")
                log.info("wrote %s session to %s", auth_source, aocd_token_path)
