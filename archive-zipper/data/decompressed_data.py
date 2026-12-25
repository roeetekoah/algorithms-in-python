from datetime import datetime
from hashlib import md5
from typing import Optional, Any

from Crypto.Cipher import AES

from data.data import *

from archive.archive_encryptor import ArchiveEncryptor, decrypt

from general.byte_ops import concat_byte, ENDIANNESS

from headers.encrypted_header import *
from headers.data_header import *
from headers.header import Header


class DecompressedData(Data):
    """
    Class for handling decompressed data.
    """

    def __init__(self, raw_bytes: bytes, encryptor: Optional[ArchiveEncryptor] = None, run_length: int = 1):
        """
        Initialize the DecompressedData.
        :param raw_bytes: The raw bytes of the data.
        :param encryptor: The ArchiveEncryptor instance.
        :param run_length: The run length for decompression.
        """
        self._run_length = run_length

        self.encd_header: Optional[Header] = None
        self._encrypted: bool = False

        if encryptor is not None:
            self._encrypted = True
            raw_bytes = self.decrypt_chunk(raw_bytes, encryptor)

        self._raw_header = raw_bytes[0:HEADER_SIZE]
        self.header = Header(HEADER_SIZE, HEADER_FIELDS)

        file_bytes = raw_bytes[HEADER_SIZE:self.compressed_size]
        super().__init__(file_bytes)

    def __str__(self):
        """
        String representation of the DecompressedData.
        :return: String representation of the DecompressedData.
        """
        last_modified_time = datetime.fromtimestamp(self.last_modified)
        last_modified_str = last_modified_time.strftime("%Y/%m/%d %H:%M:%S")

        return (f"{self.file_name}\n"
                f"{self.compression_type}\n"
                f"{self.compression_time}\n"
                f"{self.compression_ratio}%\n"
                f"{self.display_md5[:20]} ...\n"
                f"{self.validate_compressed_data()}\n"
                f"{last_modified_str}")

    @property
    def last_modified(self):
        """
        Get the last modified time.
        :return: The last modified time.
        """
        return self.header.get_field_by_name("last_modified").t_value

    @property
    def compression_ratio(self):
        """
        Get the compression ratio.
        :return: The compression ratio.
        """
        if self.original_size == 0:
            return 100

        return round((self.compressed_size / self.original_size) * 100)

    @property
    def display_md5(self):
        """
        Get the MD5 hash for display.
        :return: The MD5 hash for display.
        """
        return str(hex(self.compressed_md5)).upper()[2:]

    @property
    def run_length(self):
        """
        Get the run length.
        :return: The run length.
        """
        return self._run_length

    @run_length.setter
    def run_length(self, value):
        """
        Set the run length.
        :param value: The run length to set.
        """
        self._run_length = value

    @property
    def encrypted(self) -> bool:
        """
        Check if the data is encrypted.
        :return: True if the data is encrypted, False otherwise.
        """
        return self._encrypted

    @property
    def raw_header(self) -> bytes:
        """
        Get the raw header bytes.
        :return: The raw header bytes.
        """
        return self._raw_header

    @property
    def header(self) -> Header:
        """
        Get the Header object.
        :return: The Header object.
        """
        return self._header

    @header.setter
    def header(self, val: Header):
        """
        Set the Header object.
        :param val: The Header object to set.
        """
        self._header = val
        self._header.from_bytes(self._raw_header)

        if not self.validate_header():
            raise DataCorruptionError("File header is corrupted")

    def validate_header(self):
        """
        Validate the header.
        :return: True if the header is valid, False otherwise.
        """
        if not self.raw_header[0:len(DATA_MAGIC)] != DATA_MAGIC.decode("utf-8"):
            return False

        return True

    @property
    def magic(self) -> str:
        """
        Get the magic value.
        :return: The magic value.
        """
        return self.header.get_field_by_name("magic").t_value

    @property
    def header_size(self) -> int:
        """
        Get the header size.
        :return: The header size.
        """
        return self.header.get_field_by_name("size").t_value

    @property
    def compression_time(self) -> str:
        """
        Get the compression time.
        :return: The compression time.
        """
        t_value = datetime.fromtimestamp(self.header.get_field_by_name("compression_time").t_value)
        return t_value.strftime("%S.%f")[:-3] + " seconds"

    @property
    def original_size(self) -> int:
        """
        Get the original size.
        :return: The original size.
        """
        return self.header.get_field_by_name("original_size").t_value

    @property
    def compressed_size(self) -> int:
        """
        Get the compressed size.
        :return: The compressed size.
        """
        return self.header.get_field_by_name("compressed_size").t_value

    @property
    def total_size(self) -> int:
        """
        Get the total size.
        :return: The total size.
        """
        total_size = self.header.get_field_by_name("compressed_size").t_value
        if self.encrypted and self.encd_header is not None:
            total_size = ENCRYPTED_HEADER_SIZE + self.encd_header.get_field_by_name("chunk_size").t_value

        return total_size

    @property
    def compression_type(self) -> int:
        """
        Get the compression type.
        :return: The compression type.
        """
        return self.header.get_field_by_name("compression_type").t_value

    @property
    def file_name(self) -> str:
        """
        Get the file name.
        :return: The file name.
        """
        return self.header.get_field_by_name("file_name").t_value

    def decompress(self):
        """
        Decompress the raw bytes.
        """
        bytes_arr = bytearray(self._raw_bytes)

        decompressed = bytearray()
        byte_index = 0

        while byte_index < len(bytes_arr) - self.run_length:
            count_ind, run_ind = byte_index, byte_index + 1

            count = bytes_arr[count_ind]
            run_bytes = bytes_arr[run_ind:run_ind + self.run_length]

            decompressed += concat_byte(run_bytes, count)

            byte_index += self.run_length + COUNT_FIELD_SIZE

        self.bytes = bytes(decompressed)

    def decrypt_chunk(self, raw_bytes: bytes, encryptor: ArchiveEncryptor) -> bytes:
        """
        Decrypt a chunk of raw bytes.
        :param raw_bytes: The raw bytes to decrypt.
        :param encryptor: The ArchiveEncryptor instance.
        :return: The decrypted bytes.
        """
        self.encd_header = Header(ENCRYPTED_HEADER_SIZE, ENCRYPTED_HEADER_FIELDS)
        self.encd_header.from_bytes(raw_bytes[0:ENCRYPTED_HEADER_SIZE])

        chunk_size = self.encd_header.get_field_by_name("chunk_size").t_value
        return encryptor.decrypt(raw_bytes[ENCRYPTED_HEADER_SIZE:chunk_size + ENCRYPTED_HEADER_SIZE])

    @property
    def compressed_md5(self):
        """
        Get the MD5 hash of the compressed data.
        :return: The MD5 hash of the compressed data.
        """
        return self.header.get_field_by_name("compressed_md5").t_value

    def validate_compressed_data(self):
        """
        Validate the compressed data.
        :return: True if the compressed data is valid, False otherwise.
        """
        if self.compressed_md5 != int.from_bytes(md5(self._raw_bytes).digest(), ENDIANNESS):
            return False

        return True
