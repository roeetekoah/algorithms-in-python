import os
from pathlib import PureWindowsPath
import time
from datetime import datetime
from hashlib import md5
from typing import Optional, List
from prettytable import PrettyTable

from archive.archive_encryptor import ArchiveEncryptor
from data.data import DataHeaderCorruption, DataCompressedCorruption

from data.decompressed_data import DecompressedData, DataSizesMismatchError, DataCorruptionError

from general.files import BinaryFile
from general.byte_ops import datetime_from_timestamp, bytes_to_size_str, ENDIANNESS
from general.timers import timing
from headers.data_header import DataHeaderFields

from headers.header import Header
from headers.archive_header import *


class ArchiveError(Exception):
    """Exception raised for errors in the archive path."""
    def __init__(self, message: str, error_code: int = 0) -> None:
        super().__init__(message)
        self.error_code = error_code

class ArchivePathError(ArchiveError):
    """Exception raised for errors in the archive path."""
    def __init__(self, message: str, error_code: int = 0) -> None:
        super().__init__(message)
        self.error_code = error_code

class ArchiveHeaderError(ArchiveError):
    """Exception raised for errors in the archive header."""
    def __init__(self, message: str, error_code: int = 0) -> None:
        super().__init__(message)
        self.error_code = error_code


class ArchiveReader:
    """
    Class for reading and parsing an archive file.
    """
    TABLE_FIELDS = ["Magic", "Header Size", "Archive Size", "Number of Files", "Compression Time",
                    "Name", "Run Size (bytes)", "Encryption", "Root Dir", "Health"]

    FILES_TABLE_FIELDS = ["ID", "File Name", "Compression Type", "Compression Time", "Compression Ratio",
                          "MD5", "Health", "Last Modified"]

    def __init__(self, archive_handle: BinaryFile, out: Optional[str] = None,
                 encryptor: Optional[ArchiveEncryptor] = None):
        """
        Initialize the ArchiveReader with an archive handle, an output directory, and an encryptor.
        :param archive_handle: The handle to the archive file.
        :param out: The directory to output the decompressed files to.
        :param encryptor: The ArchiveEncryptor to use for decryption.
        """

        ArchiveReader.validate_construction_args(archive_handle, out, encryptor)

        self._archive_handle = archive_handle
        self._raw_bytes = bytearray(self._archive_handle.read())

        self._raw_header = self._raw_bytes[:HEADER_SIZE]
        self._raw_bytes = self._raw_bytes[HEADER_SIZE:]

        self.header = Header(HEADER_SIZE, HEADER_FIELDS)

        self._file_dts: List[DecompressedData] = []

        self._parsed = False

        self._out = out

        self._encryptor = encryptor

    def __repr__(self):
        """
        Return a string representation of the ArchiveReader.
        """
        tbl = PrettyTable()
        tbl.field_names = self.TABLE_FIELDS

        comp_time = datetime.fromtimestamp(self.total_compression_time)
        comp_time_str = comp_time.strftime("%S.%f")[:-3] + " seconds"

        header_size_str = bytes_to_size_str(self.size)
        archive_size_str = bytes_to_size_str(self.archive_size)
        encrypted_str = "N/A" if not self.encrypted else hex(self.encrypted)[2:20].upper() + "..."

        root_dir_str = self.root_dir if self.root_dir else "N/A"

        health = str(self.health) + "%"

        tbl.add_row([self.magic,
                     header_size_str,
                     archive_size_str,
                     self.number_of_files,
                     comp_time_str,
                     self.archive_name,
                     self.run_length,
                     encrypted_str,
                     root_dir_str,
                     health])

        return str(tbl)

    def __str__(self):
        """
        Return a string representation of the ArchiveReader.
        """
        archive_str = self.__repr__()

        if self.encrypted and not self.valid_password:
            return archive_str + "\n\nYou entered an incorrect password. Cannot decrypt the archive.\n"

        archive_str += "\nFiles In Archive:\n"

        tbl = PrettyTable()
        tbl.field_names = self.FILES_TABLE_FIELDS

        for ind, file in enumerate(self.archive_file_data):
            tbl.add_row([ind + 1] + str(file).split("\n"))

        archive_str += str(tbl)
        return archive_str

    @property
    def archive_file_data(self):
        """
        Getter for the archive file data.
        """
        return self._file_dts

    @property
    def health(self):
        """
        Calculate and return the health of the archive.
        """
        if not self._file_dts or len(self._file_dts) == 0:
            return 0

        healthy_data_chunks = 0
        for file_dt in self._file_dts:
            if not file_dt.validate_compressed_data():
                continue

            healthy_data_chunks += 1

        return round((healthy_data_chunks / len(self._file_dts)) * 100)

    @property
    def valid_password(self) -> bool:
        """
        Check if the provided password is valid.
        """
        if self.encrypted is None:
            return True

        if self.encryptor is None or not self.encryptor.password:
            return False

        return self.encryptor.password == self.encrypted.to_bytes(SHA_256, ENDIANNESS)

    @property
    def encryptor(self):
        """
        Getter for the encryptor.
        """
        return self._encryptor

    @encryptor.setter
    def encryptor(self, value):
        """
        Setter for the encryptor.
        """
        self._encryptor = value

    @property
    def encrypted(self) -> Optional[int]:
        """
        Getter for the encrypted value.
        """
        try:
            return self.header.get_field_by_name("encrypted").t_value
        except KeyError:
            return None

    @property
    def archive_handle(self):
        """
        Getter for the archive handle.
        """
        return self._archive_handle

    @archive_handle.setter
    def archive_handle(self, value):
        """Setter for the _archive_handle."""
        self._archive_handle = value

    @property
    def out(self):
        """
        Getter for the output directory.
        """
        return self._out

    @out.setter
    def out(self, value):
        """
        Setter for the output directory.
        """
        self._out = value

    @property
    def parsed(self):
        """
        Check if the archive has been parsed.
        """
        return self._parsed

    @parsed.setter
    def parsed(self, value):
        """
        Set the parsed status of the archive.
        """
        self._parsed = value

    @property
    def total_compression_time(self) -> Optional[int]:
        """Getter for the total compression time from the header fields."""
        try:
            return self.header.get_field_by_name("total_compression_time").t_value

        except KeyError:
            return None

    @property
    def archive_name(self) -> Optional[str]:
        """Getter for the archive name from the header fields."""
        try:
            return self.header.get_field_by_name("archive_name").t_value
        except KeyError:
            return None

    @property
    def raw_bytes(self) -> bytearray:
        """
        Getter for the raw bytes of the archive.
        """
        return self._raw_bytes

    @raw_bytes.setter
    def raw_bytes(self, value: bytearray) -> None:
        """
        Setter for the raw bytes of the archive.
        """
        self._raw_bytes = value

    @property
    def header(self):
        """
        Getter for the archive header.
        """
        return self._header

    @header.setter
    def header(self, value: Header) -> None:
        """
        Setter for the archive header.
        """
        self._header = value
        self._header.from_bytes(self._raw_header)

        if not self.validate_header():
            raise ArchiveHeaderError("Archive header is corrupted")

    @property
    def magic(self) -> Optional[str]:
        """Getter for the magic value from the header fields."""
        try:
            return self.header.get_field_by_name("magic").t_value

        except KeyError:
            return None

    @property
    def size(self) -> Optional[int]:
        """Getter for the size value from the header fields."""
        try:
            return self.header.get_field_by_name("size").t_value

        except KeyError:
            return None

    @property
    def archive_size(self) -> Optional[int]:
        """Getter for the archive size value from the header fields."""
        try:
            return self.header.get_field_by_name("archive_size").t_value

        except KeyError:
            return None

    @property
    def number_of_files(self) -> Optional[int]:
        """Getter for the number of files from the header fields."""
        try:
            return self.header.get_field_by_name("number_of_files").t_value
        except KeyError:
            return None

    @property
    def run_length(self) -> Optional[int]:
        """Getter for the run length from the header fields."""
        try:
            return self.header.get_field_by_name("run_length").t_value
        except KeyError:
            return None

    def validate_header(self):
        """
        Validate the archive header.
        :return: True if the header is valid, False otherwise.
        """
        if self.magic != MAGIC.decode("utf-8"):
            return False

        return True

    def parse_archive_files(self):
        """
        Parse the archive files. Creates a DecompressedData instance for each file in the archive.
        """
        byte_index = 0
        while byte_index < len(self.raw_bytes):
            try:
                file_dt = DecompressedData(self.raw_bytes[byte_index:], encryptor=self.encryptor,
                                           run_length=self.run_length)

                if not file_dt.validate_compressed_data():
                    raise DataCompressedCorruption

                file_dt.decompress()

                byte_index += file_dt.total_size

                self._file_dts.append(file_dt)

            except DataHeaderCorruption:
                raise ArchiveHeaderError(f"Invalid file header at byte {byte_index}")
            except DataSizesMismatchError:
                raise ArchiveHeaderError("Inconsistent file sizes")
            finally:
                self.parsed = True

    def get_out_dir(self, here=False):
        """
        Get the output directory. If 'here' is True, returns the current working directory.
        :param here: A boolean indicating whether to get the current working directory.
        :return: The output directory as a string.
        """
        if here:
            return os.getcwd()

        dir_name = self.out if self.out else input("Enter the directory name to decompress the files to: ")
        if not os.path.exists(dir_name):
            os.mkdir(dir_name)

        return dir_name

    def write_file(self, file, dir_name, root_dir=""):
        if not self.parsed:
            raise ArchiveError("Archive not parsed yet")

        name = self.valid_name(file.file_name)
        with open(os.path.join(root_dir or dir_name, name), "xb") as stream:
            stream.write(file.bytes[:file.original_size])

    @staticmethod
    def valid_name(name):
        # Each archive entry has a single basename.
        if (not name or name in {".", ".."} or any(c in name for c in "/\\:\x00")
                or name.rstrip(". ") != name or PureWindowsPath(name).is_reserved()):
            raise ArchivePathError("Invalid archive entry name")
        return name

    def write_files(self, dir_name):
        if not self.parsed:
            raise ArchiveError("Archive not parsed yet")

        root_dir = self.get_root_dir(dir_name)

        for file in self._file_dts:
            self.write_file(file, dir_name, root_dir)

    def decompress_to_dir(self, here=False):
        """
        Decompress the archive to a directory. If 'here' is True, decompresses to the current working directory.
        :param here: A boolean indicating whether to decompress to the current working directory.
        """
        dir_name = self.get_out_dir(here=here)
        self.write_files(dir_name)

    @classmethod
    def validate_construction_args(cls, archive_handle, out, encryptor):
        """
        Validate the arguments for constructing an ArchiveReader.
        :param archive_handle: The handle to the archive file.
        :param out: The output directory.
        :param encryptor: The ArchiveEncryptor for decryption.
        """
        if not isinstance(archive_handle, BinaryFile):
            raise TypeError("archive_handle must be a BinaryFile instance")

        if not isinstance(out, (str, type(None))):
            raise TypeError("out must be a string or None")

        if not isinstance(encryptor, (ArchiveEncryptor, type(None))):
            raise TypeError("encryptor must be an ArchiveEncryptor instance or None")

    @property
    def root_dir(self):
        if self.header.get_field_by_name("root_dir") == '\0' or self.header.get_field_by_name("root_dir") is None:
            return None

        return self.header.get_field_by_name("root_dir").t_value

    def get_root_dir(self, dir_name):
        if self.root_dir is None or self.root_dir == "" or self.root_dir == '\0':
            return dir_name

        target = os.path.join(dir_name, self.valid_name(self.root_dir))
        os.mkdir(target)
        return target
