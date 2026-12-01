import hashlib
from pwdlib import PasswordHash

passwordHash = PasswordHash.recommended()


def hashPassword(password: str) -> str:
    return passwordHash.hash(password)


def verifyPassword(plain_password: str, hashedPassword: str) -> bool:
    return passwordHash.verify(plain_password, hashedPassword)


def hashToken(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()