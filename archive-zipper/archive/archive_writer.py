import os
import time
from hashlib import md5
from typing import List, Union, Optional

from archive.archive_encryptor import ArchiveEncryptor
from data.data import DataError
from general.byte_ops import ENDIANNESS
from general.files import BinaryFileManager

from data.compressed_data import CompressedData, NegativeRunLength, ChangeRunLength, EmptyDataError

from headers.archive_header import *
from headers.encrypted_header import *
from headers.header import Header


class ArchiveWriterError(Exception):
    """Base exception class for RLE archive-related errors."""
    pass

class ArchiveWriterInitializationError(ArchiveWriterError):
    """Exception raised when initializing RLE archive fails."""
    pass

class CompressionError(ArchiveWriterError):
    """Exception raised during compression failures."""
    pass

class ArchiveWriterFileError(ArchiveWriterError):
    """Exception raised for file-specific errors in the RLE archive."""
    pass

class ArchiveWriterNotInitialized(ArchiveWriterError):
    """Exception raised for file-specific errors in the RLE archive."""
    pass


class ArchiveWriter:
    """
    Class for writing and compressing an archive file.
    """
    CRT_MODE = "wb"
    EXTENSION = ".rzip"
    MAGIC = [0x52, 0x4C, 0x45, 0x00]
    HEADER_SIZE = 32

    def __init__(self, archive_path: str, file_mng: BinaryFileManager, encryptor: Optional[ArchiveEncryptor] = None,
                 run_length: int = 0, overwrite: bool = False):
        """
        Initialize the ArchiveWriter.
        :param archive_path: Path to the archive file.
        :param file_mng: BinaryFileManager instance.
        :param encryptor: ArchiveEncryptor instance or None.
        :param run_length: Run length for compression.
        :param overwrite: Boolean indicating whether to overwrite existing files.
        """

        ArchiveWriter.validate_archive_args(archive_path, file_mng, encryptor, run_length, overwrite)

        self._run_length = run_length

        self._compression_end = 0
        self._compression_start = 0

        self._archive_path: str = archive_path
        if len(self.archive_name) >= STR_MAX:
            raise ArchiveWriterError("Archive name too long")

        self._archive = None
        self._file_mng: BinaryFileManager = file_mng

        self._files: List[Union[CompressedData]] = []
        if not self.initialize_files():
            raise ArchiveWriterError("RLE constructor")

        self._header: Optional[Header] = None
        self._encryptor: Optional[ArchiveEncryptor] = encryptor

    @property
    def run_length(self):
        """Getter for the _run_length."""
        return self._run_length

    @property
    def encryptor(self):
        """Getter for the _encryptor."""
        return self._encryptor

    @encryptor.setter
    def encryptor(self, value):
        """Setter for the _encryptor."""
        self._encryptor = value

    @property
    def encrypted(self) -> Union[bytes, bool]:
        """Returns the password if the archive is encrypted, False otherwise."""
        if self.encryptor is None:
            return False

        return self.encryptor.password

    @property
    def extension(self):
        """
        Getter for the EXTENSION.
        """
        return EXTENSION

    @property
    def archive_initialized(self):
        """
        Returns True if the archive is initialized, False otherwise.
        """
        return self._archive is not None

    @property
    def archive_size(self) -> int:
        """
        Returns the total size of the archive.
        """
        sz = 0
        for file in self._files:
            sz += file.total_size

        return sz

    @property
    def total_compression_time(self) -> float:
        """
        Returns the total time taken to compress the files.
        """
        return self._compression_end - self._compression_start

    @property
    def archive_name(self) -> bytes:
        """
        Returns the name of the archive.
        """
        return os.path.basename(self._archive_path).encode("utf-8")

    def initialize_files(self) -> bool:
        """
        Initialize files for compression.
        :return: Boolean indicating success of file initialization.
        """
        for file_name, file_bytes in self._file_mng.read_all_files():
            try:
                self._files.append(CompressedData(file_name, file_bytes, self.run_length))

            except EmptyDataError as e:
                self._files.append(e.empty_dt)
                continue

            except ChangeRunLength as e:
                return self.reinitialize_files(e.run_length)

            except ArchiveWriterFileError as e:
                print(f"Error reading file {file_name}: {e}. Skipping the file...")
                continue

            except DataError as e:
                print(f"Error reading file {file_name}: {e}")
                continue

        return True

    def close_archive(self) -> None:
        """
        Close the archive file.
        """
        if not self.archive_initialized:
            return

        self._archive.close()
        self._archive = None

    def compress_files(self):
        """
        Compress the files in the archive.
        """
        self._compression_start = time.time()

        for file in self._files:
            try:
                if not file.initialize_compression():
                    raise ArchiveWriterInitializationError

                file.compress()

            except ArchiveWriterError as e:
                print(f"Error compressing file {file.file_name}: {e}")
                continue

            except DataError as e:
                print(f"Error compressing file {file.file_name}: {e}")
                continue

        self._compression_end = time.time()

    @property
    def magic(self):
        """
        Getter for the MAGIC.
        """
        return bytes(MAGIC)

    @property
    def archive_header_size(self):
        """
        Returns the size of the archive header.
        """
        return HEADER_SIZE

    @property
    def number_of_files(self):
        """
        Returns the number of files in the archive.
        """
        return self._file_mng.number_of_files

    @property
    def run_length_field(self):
        """
        Returns the run length field as bytes.
        """
        return self.run_length.to_bytes(BYTE, ENDIANNESS)

    @property
    def number_of_files_field(self) -> int:
        """
        Returns the number of files as bytes.
        """
        return self._file_mng.number_of_files

    @property
    def archive_header_checksum(self) -> bytes:
        """
        Returns the checksum of the archive header.
        """
        return bytes(md5(self._header.to_bytes()).digest())

    @property
    def root_dir(self) -> bytes:
        """
        Returns the root directory of the archive.
        """
        if self._file_mng.root_dir is None:
            return b'\0'

        return self._file_mng.root_dir.encode("utf-8")

    def create_header(self):
        """
        Create the archive header.
        """
        self._header = Header(HEADER_SIZE, HEADER_FIELDS)
        self._header.set_fields({
            ArchiveHeader.magic.name: self.magic,
            ArchiveHeader.size.name: self.archive_header_size,
            ArchiveHeader.archive_size.name: self.archive_size,
            ArchiveHeader.number_of_files.name: self.number_of_files_field,
            ArchiveHeader.total_compression_time.name: self.total_compression_time,
            ArchiveHeader.archive_name.name: self.archive_name,
            ArchiveHeader.encrypted.name: self.encrypted,
            ArchiveHeader.run_length.name: self.run_length_field,
            ArchiveHeader.root_dir.name: self.root_dir
        })

    def write_header(self):
        """
        Write the archive header.
        """
        if not self.archive_initialized:
            raise ArchiveWriterNotInitialized

        self.create_header()
        header_bytes = self._header.to_bytes()
        self._archive.write(header_bytes)

    def create_archive_file(self):
        """
        Create the archive file.
        """
        self._archive = open(self._archive_path, "wb")
        self.write_header()

    def append_file(self, file_data: CompressedData):
        """
        Append a file to the archive.
        :param file_data: CompressedData instance representing the file.
        """
        if self.archive_initialized:
            self.close_archive()

        self._archive = open(self._archive_path, "ab")

        if not self.archive_initialized:
            raise ArchiveWriterNotInitialized("Trying to append data to a None-Type archive")

        compressed_bytes = file_data.to_file()
        encrypted_bytes = self.get_encrypted_bytes(compressed_bytes)

        if self.encrypted:
            assert compressed_bytes == self.encryptor.decrypt(encrypted_bytes[ENCRYPTED_HEADER_SIZE:])

        self._archive.write(encrypted_bytes)

    def add_files_to_archive(self):
        """
        Add all files to the archive.
        """
        for file in self._files:
            self.append_file(file)

    def create_archive(self, overwrite: bool = True):
        """
        Create the archive with all files.
        :param overwrite: Boolean indicating whether to overwrite existing files.
        """
        if self.archive_initialized and not overwrite:
            raise ArchiveWriterError

        try:
            self.compress_files()
            self.create_archive_file()
            self.add_files_to_archive()

        except ArchiveWriterError:
            raise ArchiveWriterError("Unhandled Archive Error")

        finally:
            if self.archive_initialized:
                self._archive.close()

    def get_encrypted_header(self, encrypted_bytes) -> Header:
        """
        Create the encrypted header.
        """
        encrypted_header = Header(ENCRYPTED_HEADER_SIZE, ENCRYPTED_HEADER_FIELDS)
        encrypted_header.set_fields({
            EncryptedHeader.magic.name: ENCRYPTED_MAGIC,
            EncryptedHeader.header_size.name: ENCRYPTED_HEADER_SIZE,
            EncryptedHeader.chunk_size.name: len(encrypted_bytes)
        })

        return encrypted_header

    def get_encrypted_bytes(self, compressed_bytes):
        """
        Get the encrypted bytes.
        """
        if not self.encrypted:
            return compressed_bytes

        encrypted_bytes = self.encryptor.encrypt(compressed_bytes)
        encrypted_header = self.get_encrypted_header(encrypted_bytes)

        return encrypted_header.to_bytes() + encrypted_bytes

    @classmethod
    def validate_archive_args(cls, archive_path: str, file_mng: BinaryFileManager, encryptor: ArchiveEncryptor,
                              run_length: int, overwrite: bool) -> None:
        """
        Validate the arguments for constructing an ArchiveWriter.
        :param archive_path: Path to the archive file.
        :param file_mng: BinaryFileManager instance.
        :param encryptor: ArchiveEncryptor instance or None.
        :param run_length: Run length for compression.
        :param overwrite: Boolean indicating whether to overwrite existing files.
        """
        if not isinstance(run_length, int) or run_length < 0:
            raise ValueError("Run length must be a positive integer")

        if not isinstance(overwrite, bool):
            raise ValueError("Overwrite must be a boolean value")

        if not isinstance(file_mng, BinaryFileManager):
            raise TypeError("File manager must be an instance of BinaryFileManager")

        if not isinstance(encryptor, (ArchiveEncryptor, type(None))):
            raise ValueError("Encryptor must be an instance of ArchiveEncryptor or None")

        if not isinstance(archive_path, str):
            raise ValueError("Archive path must be a string")

    def reinitialize_files(self, run_length: int):
        """
        Reinitialize the files with a new run length.
        :param run_length: New run length.
        """
        self._run_length = run_length
        self._files.clear()

        return self.initialize_files()
