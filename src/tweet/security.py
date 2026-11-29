import hashlib


from pwdlib import PasswordHash # pwdlib is a Python library for password hashing and verification.
# PasswordHash is a class provided by this library.

passwordHash = PasswordHash.recommended()




def hashPassword(password:str)->str:
    return passwordHash.hash(password)

def verifyPassword(plain_password:str, hashedPassword:str) -> bool:
    return passwordHash.verify(hashedPassword, plain_password)


def hashToken(token:str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()  


'''
token.encode() converts the token string into bytes.
hashlib.sha256() calculates its SHA-256 hash.
.hexdigest() returns the hash as a hexadecimal string (64 characters).



'''