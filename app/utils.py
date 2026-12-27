from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()


def hash(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password, hashed) -> bool:
    return password_hash.verify(password, hashed)
