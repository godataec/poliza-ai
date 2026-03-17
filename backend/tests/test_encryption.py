import pytest

from app.services.encryption import encrypt, decrypt


class TestEncryption:
    def test_round_trip(self):
        """T1.5: decrypt(encrypt(x)) == x"""
        plaintext = "juan.montiel@godata.com.ec"
        assert decrypt(encrypt(plaintext)) == plaintext

    def test_round_trip_with_special_chars(self):
        plaintext = "Juan Carlos Montiel — Ñoño"
        assert decrypt(encrypt(plaintext)) == plaintext

    def test_distinct_ciphertexts(self):
        """IV aleatorio garantiza que el mismo plaintext produce ciphertexts distintos."""
        plaintext = "juan.montiel@godata.com.ec"
        assert encrypt(plaintext) != encrypt(plaintext)

    def test_empty_string(self):
        assert decrypt(encrypt("")) == ""
