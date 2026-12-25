from typing import Optional

from Crypto.Cipher import AES
from Crypto.Hash import SHA256
from Crypto.Util.Padding import pad, unpad

class ArchiveEncryptor:
    """
    A class that provides methods for encrypting and decrypting data using AES encryption and SHA256 password hashing.
    """
    def __init__(self, password):
        """
        Initialize the ArchiveEncryptor with a password.
        :param password: The password to use for encryption and decryption.
        """
        self._password = ArchiveEncryptor._hash_password(password)

    @classmethod
    def _hash_password(cls, password):
        """
        Hash the provided password using SHA256.
        :param password: The password to hash.
        :return: The hashed password.
        """
        return SHA256.new(password.encode()).digest()

    @property
    def password(self):
        """Getter for the _password."""
        return self._password

    def encrypt(self, archive_bytes: bytes):
        """
        Encrypt the provided bytes using AES encryption.
        :param archive_bytes: The bytes to encrypt.
        :return: The encrypted bytes.
        """
        cipher = AES.new(self.password, AES.MODE_ECB)
        encrypted = cipher.encrypt(pad(archive_bytes, AES.block_size))
        return encrypted

    def decrypt(self, archive_bytes: bytes):
        """
        Decrypt the provided bytes using AES decryption.
        :param archive_bytes: The bytes to decrypt.
        :return: The decrypted bytes.
        """
        cipher = AES.new(self.password, AES.MODE_ECB)
        return unpad(cipher.decrypt(archive_bytes), AES.block_size)

    @classmethod
    def get_encryptor_for_password(cls, password: Optional[str]):
        """
        Get an ArchiveEncryptor instance for the provided password.
        :param password: The password to use for the ArchiveEncryptor.
        :return: An ArchiveEncryptor instance if a password is provided, None otherwise.
        """
        if password is None:
            return None

        return cls(password)


def decrypt(func, encryptor, bytes):
    """
    A decorator function to decrypt the bytes of an object before calling a function.
    :param func: The function to call after decryption.
    :param encryptor: The ArchiveEncryptor to use for decryption.
    :param bytes: The bytes to decrypt.
    :return: The result of the function call.
    """
    def wrapper(self, *args, **kwargs):
        if self.encryptor is not None:
            self._bytes = self.encryptor.decrypt(self._bytes)

        return func(self, *args, **kwargs)

    return wrapper
