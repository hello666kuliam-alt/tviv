"""
Модуль шифрования для tviv Safe
Использует AES-256-GCM + Argon2id для вывода ключа
"""

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from argon2.low_level import hash_secret_raw, Type
import os
import secrets


class CryptoEngine:
    """Движок шифрования данных сейфа"""

    def __init__(self):
        self._key: bytes | None = None

    def derive_key(self, master_password: str, salt: bytes) -> bytes:
        """Выводит 32-байтовый ключ из мастер-пароля с помощью Argon2id"""
        return hash_secret_raw(
            secret=master_password.encode("utf-8"),
            salt=salt,
            time_cost=3,
            memory_cost=65536,  # 64 MB
            parallelism=4,
            hash_len=32,
            type=Type.ID,
        )

    def generate_salt(self) -> bytes:
        return secrets.token_bytes(16)

    def set_key(self, key: bytes):
        self._key = key

    def encrypt(self, plaintext: bytes) -> bytes:
        if self._key is None:
            raise RuntimeError("Ключ не установлен")

        nonce = secrets.token_bytes(12)  # 96-bit nonce for GCM
        aesgcm = AESGCM(self._key)
        ciphertext = aesgcm.encrypt(nonce, plaintext, None)
        return nonce + ciphertext

    def decrypt(self, data: bytes) -> bytes:
        if self._key is None:
            raise RuntimeError("Ключ не установлен")

        nonce = data[:12]
        ciphertext = data[12:]
        aesgcm = AESGCM(self._key)
        return aesgcm.decrypt(nonce, ciphertext, None)

    def clear_key(self):
        self._key = None
