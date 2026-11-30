"""Replaces Mealie's default admin login before the public port opens.

Mealie creates admin "changeme@example.com" / "MyPassword" on a fresh
database. This signs in with that login on the private port, sets the e-mail,
name and password from MEALIE_ADMIN_* and exits 0. Exit 1 means the bootstrap
failed and Mealie must not be served. Secrets are never printed.
"""
import json
import os
import re
import secrets
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE = sys.argv[1]
DEFAULT_EMAIL, DEFAULT_PASSWORD = "changeme@example.com", "MyPassword"
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def log(msg: str) -> None:
    print(f"[railway-admin] {msg}", file=sys.stderr, flush=True)


def call(method: str, path: str, token: str | None = None, data=None, form: bool = False):
    headers = {"Accept": "application/json"}
    body = None
    if form:
        body = urllib.parse.urlencode(data).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    elif data is not None:
        body = json.dumps(data).encode()
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(BASE + path, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.status, json.loads(resp.read() or b"null")
    except urllib.error.HTTPError as err:
        return err.code, None


def main() -> int:
    email = os.environ.get("MEALIE_ADMIN_EMAIL", "").strip()
    if not EMAIL_RE.match(email):
        log(f"WARNING: MEALIE_ADMIN_EMAIL '{email}' is not an e-mail address. Using admin@example.com.")
        email = "admin@example.com"
    name = re.sub(r"[\r\n]", "", os.environ.get("MEALIE_ADMIN_NAME", "Admin")).strip()[:60] or "Admin"
    password = os.environ.get("MEALIE_ADMIN_PASSWORD", "")
    if len(password) < 8 or "\n" in password:
        log("WARNING: MEALIE_ADMIN_PASSWORD is empty, multi-line or shorter than 8 characters. "
            "The admin gets a random password nobody knows; use 'Forgot password' with SMTP, or delete the "
            "Postgres and Mealie volumes and redeploy with a valid password.")
        password = secrets.token_urlsafe(24)

    status, tok = call("POST", "/api/auth/token", data={"username": DEFAULT_EMAIL, "password": DEFAULT_PASSWORD}, form=True)
    if status != 200 or not tok:
        log(f"Default admin login refused (HTTP {status}); the admin was already set up. Nothing changed.")
        return 0
    token = tok["access_token"]
    status, me = call("GET", "/api/users/self", token)
    if status != 200 or not me:
        log(f"ERROR: reading the default admin failed (HTTP {status}).")
        return 1
    me.update({"email": email, "fullName": name})
    status, _ = call("PUT", f"/api/users/{me['id']}", token, me)
    if status != 200:
        log(f"WARNING: updating e-mail and name failed (HTTP {status}); keeping changeme@example.com.")
        email = DEFAULT_EMAIL
    status, _ = call("PUT", "/api/users/password", token, {"currentPassword": DEFAULT_PASSWORD, "newPassword": password})
    if status != 200:
        log(f"ERROR: changing the default password failed (HTTP {status}).")
        return 1
    status, _ = call("POST", "/api/auth/token", data={"username": DEFAULT_EMAIL, "password": DEFAULT_PASSWORD}, form=True)
    if status == 200:
        log("ERROR: the default login still works.")
        return 1
    log(f"Admin set: sign in as {email}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
