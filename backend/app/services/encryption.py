import base64
import os

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding

from app.core.config import settings

# AES-256 requires exactly 32 bytes key
def _get_key() -> bytes:
    raw = settings.ENCRYPTION_KEY.encode("utf-8")
    return raw[:32].ljust(32, b"\0")


def encrypt(value: str) -> str:
    """Encrypt plaintext with AES-256-CBC. Returns base64(iv + ciphertext)."""
    key = _get_key()
    iv = os.urandom(16)
    padder = padding.PKCS7(128).padder()
    padded = padder.update(value.encode("utf-8")) + padder.finalize()
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
    encryptor = cipher.encryptor()
    ciphertext = encryptor.update(padded) + encryptor.finalize()
    return base64.b64encode(iv + ciphertext).decode("utf-8")


def decrypt(value: str) -> str:
    """Decrypt base64(iv + ciphertext) produced by encrypt()."""
    key = _get_key()
    raw = base64.b64decode(value.encode("utf-8"))
    iv, ciphertext = raw[:16], raw[16:]
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
    decryptor = cipher.decryptor()
    padded = decryptor.update(ciphertext) + decryptor.finalize()
    unpadder = padding.PKCS7(128).unpadder()
    return (unpadder.update(padded) + unpadder.finalize()).decode("utf-8")
