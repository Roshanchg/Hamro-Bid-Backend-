import secrets

from pwdlib import PasswordHash

_pwd_config = None


def getPwdConfig():
    global _pwd_config
    if _pwd_config == None:
        pwdConfig = PasswordHash.recommended()
        _pwd_config = pwdConfig
    return _pwd_config


def getHash(plain: str):
    pwdConfig = getPwdConfig()
    return pwdConfig.hash(plain)


def matchHash(hash: str, password: str):
    pwdConfig = getPwdConfig()
    return pwdConfig.verify(password, hash=hash)


def generate_otp() -> str:
    return f"{secrets.randbelow(1_000_000):06d}"
