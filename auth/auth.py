"""
auth/auth.py
Registration / login / validation logic.

Passwords are never stored in plaintext: each password is hashed with
PBKDF2-HMAC-SHA256 using a per-user random salt (via Python's stdlib
`hashlib`, no extra dependency required).
"""

from __future__ import annotations

import hashlib
import hmac
import os
import re
import secrets
from dataclasses import dataclass
from typing import Optional

from database import db

PBKDF2_ITERATIONS = 260_000
USERNAME_RE = re.compile(r"^[a-zA-Z0-9_]{3,20}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@dataclass
class AuthResult:
    success: bool
    message: str
    user: Optional[dict] = None


def _hash_password(password: str, salt: str) -> str:
    dk = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), PBKDF2_ITERATIONS
    )
    return dk.hex()


def _generate_salt() -> str:
    return secrets.token_hex(16)


def verify_password(password: str, salt: str, password_hash: str) -> bool:
    candidate = _hash_password(password, salt)
    return hmac.compare_digest(candidate, password_hash)


# ----------------------------------------------------------------------
# Validation
# ----------------------------------------------------------------------

def validate_username(username: str) -> Optional[str]:
    if not username:
        return "Username is required."
    if not USERNAME_RE.match(username):
        return "Username must be 3-20 characters: letters, numbers, underscore only."
    return None


def validate_email(email: str) -> Optional[str]:
    if not email:
        return "Email is required."
    if not EMAIL_RE.match(email):
        return "Enter a valid email address."
    return None


def validate_password(password: str) -> Optional[str]:
    if not password:
        return "Password is required."
    if len(password) < 8:
        return "Password must be at least 8 characters."
    if not re.search(r"[A-Za-z]", password) or not re.search(r"[0-9]", password):
        return "Password must contain both letters and numbers."
    return None


# ----------------------------------------------------------------------
# Registration / login
# ----------------------------------------------------------------------

def register_user(username: str, email: str, password: str, confirm_password: str) -> AuthResult:
    username = username.strip()
    email = email.strip().lower()

    for err in (
        validate_username(username),
        validate_email(email),
        validate_password(password),
    ):
        if err:
            return AuthResult(False, err)

    if password != confirm_password:
        return AuthResult(False, "Passwords do not match.")

    if db.username_or_email_exists(username, email):
        return AuthResult(False, "Username or email is already registered.")

    salt = _generate_salt()
    password_hash = _hash_password(password, salt)

    # First registered account becomes admin automatically.
    role = "admin" if db.count_users() == 0 else "user"

    user_id = db.create_user(username, email, password_hash, salt, role=role)
    db.log_activity(user_id, "account_created", f"Welcome {username}!")

    return AuthResult(
        True,
        "Account created successfully.",
        user={"id": user_id, "username": username, "email": email, "role": role},
    )


def login_user(username_or_email: str, password: str) -> AuthResult:
    identifier = username_or_email.strip()
    if not identifier or not password:
        return AuthResult(False, "Enter your username/email and password.")

    row = db.get_user_by_username(identifier) or db.get_user_by_email(identifier.lower())
    if row is None:
        return AuthResult(False, "Invalid login credentials.")

    if not verify_password(password, row["salt"], row["password_hash"]):
        return AuthResult(False, "Invalid login credentials.")

    db.log_activity(row["id"], "login", "User logged in")

    return AuthResult(
        True,
        "Login successful.",
        user={"id": row["id"], "username": row["username"], "email": row["email"], "role": row["role"]},
    )
