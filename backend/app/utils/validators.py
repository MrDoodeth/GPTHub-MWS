import re

EMAIL_RE = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
USERNAME_RE = re.compile(r"^[a-zA-Z0-9_-]{3,32}$")


def is_valid_email(email: str) -> bool:
    return bool(EMAIL_RE.match(email))


def is_valid_username(username: str) -> bool:
    return bool(USERNAME_RE.match(username))


def is_strong_password(password: str) -> bool:
    return len(password) >= 8
