"""Password hashing (SRDS 4.x: passwords stored only as salted hashes).

scrypt from Python's standard library: a random 16-byte salt per password and a deliberately slow,
memory-hard hash, so stolen hashes are expensive to guess. Stored as
`scrypt$<n>$<r>$<p>$<salt hex>$<hash hex>` so the cost can be raised later without breaking old hashes.
"""

import hashlib
import hmac
import secrets

_N, _R, _P, _DKLEN = 2**14, 8, 1, 32


def _scrypt(password: str, salt: bytes, n: int, r: int, p: int, dklen: int) -> bytes:
    return hashlib.scrypt(password.encode("utf-8"), salt=salt, n=n, r=r, p=p, dklen=dklen, maxmem=64 * 1024 * 1024)


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = _scrypt(password, salt, _N, _R, _P, _DKLEN)
    return f"scrypt${_N}${_R}${_P}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        scheme, n, r, p, salt_hex, digest_hex = stored.split("$")
        if scheme != "scrypt":
            return False
        expected = bytes.fromhex(digest_hex)
        actual = _scrypt(password, bytes.fromhex(salt_hex), int(n), int(r), int(p), len(expected))
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(actual, expected)


# Used when the email is unknown, so a login attempt takes the same time either way
# (the response must not reveal which emails have accounts).
DUMMY_HASH = hash_password(secrets.token_hex(16))
