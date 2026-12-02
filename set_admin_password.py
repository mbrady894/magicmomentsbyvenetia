#!/usr/bin/env python3
"""Set or change the admin.html password.

Run from this folder in your own terminal:   python3 set_admin_password.py

It asks for the new password twice (nothing is shown as you type) and writes only a
salted PBKDF2-SHA256 hash into admin.html. The password itself is never saved anywhere.
Then commit and push admin.html to publish the change.
"""
import base64
import getpass
import hashlib
import os
import re
import sys
from pathlib import Path

ITERATIONS = 310_000
ADMIN = Path(__file__).with_name("admin.html")


def main() -> int:
    pw = getpass.getpass("New admin password: ")
    if len(pw) < 12:
        print("Use at least 12 characters (a few random words works well). Nothing changed.")
        return 1
    if getpass.getpass("Type it again: ") != pw:
        print("Passwords didn't match. Nothing changed.")
        return 1

    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", pw.encode("utf-8"), salt, ITERATIONS, dklen=32)
    entry = (
        'const ADMIN_PASSWORD_HASH = { salt: "%s", iterations: %d, hash: "%s" };'
        % (base64.b64encode(salt).decode(), ITERATIONS, base64.b64encode(digest).decode())
    )

    html = ADMIN.read_text(encoding="utf-8")
    new_html, n = re.subn(r"const ADMIN_PASSWORD_HASH = [^\n]*;", entry, html, count=1)
    if n != 1:
        print("Couldn't find the ADMIN_PASSWORD_HASH line in admin.html. Nothing changed.")
        return 1
    ADMIN.write_text(new_html, encoding="utf-8")
    print("Admin password updated in admin.html. Commit and push it to publish.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
