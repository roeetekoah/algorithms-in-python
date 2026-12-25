import os
from multiprocessing import Process, Pool
import time
from hashlib import md5
from typing import List, Optional

from data.data import *
from general.byte_ops import count_run, process_chunk, MAX_RUN_COUNT

from headers.data_header import *
from headers.header import Header

COMPRESSION_MAX_COUNT = 1

class NegativeRunLength(DataError):
    """Exception raised when the run length is too big."""
    def __init__(self, msg):
        super().__init__(msg)

class ChangeRunLength(DataError):
    """Exception raised when the run length is too big."""
    def __init__(self, msg: str, run_length: int):
        super().__init__(msg)
        self.run_length = run_length

class ArchiveFileCorrupted(DataError):
    """Exception raised when the archive file is corrupted."""
    pass


class EmptyDataError(DataError):
    """Exception raised when the data is empty."""
    def __init__(self, msg, empty_dt):
        super().__init__(f"Data is empty, run length set to {empty_dt}")
        self.empty_dt = empty_dt


class CompressedData(Data):
    """
    Class for compressed data.
    """
    def __init__(self, full_path: str, raw_bytes: bytes, run_length: int = 1) -> None:
        """
        Initialize the CompressedData.
        :param full_path: Full path to the file.
        :param raw_bytes: Raw bytes of the file.
        :param run_length: Run length for compression.
        """
        super().__init__(raw_bytes)
        self._original_size = len(raw_bytes)

        if len(self.raw_bytes) == 0 or run_length == 0:
            self._run_length: Optional[int] = 0
            raise EmptyDataError("Data is empty, run length set to 0", CompressedData.empty_data(full_path))

        self._run_length = None

        if not CompressedData.validate(raw_bytes):
            raise ArchiveFileCorrupted("File's Archive is corrupted")

        self._full_path = full_path
        self._raw_bytes: bytearray = bytearray(raw_bytes)

        self._byte_index: Optional[int] = None

        self.run_length = run_length

        self._compressed: bool = False
        self._header: Optional[Header] = None

        self._compression_start_time: float = 0
        self._compression_end_time: float = 0

    @classmethod
    def empty_data(cls, filename):
        """
        Create an empty data instance.
        :param filename: Name of the file.
        :return: An instance of CompressedData with empty data.
        """
        return cls(filename, b"\0", 1)

    @property
    def run_length(self):
        """
        Get the run length.
        :return: The run length.
        """
        return self._run_length

    @run_length.setter
    def run_length(self, run_length: int):
        """
        Set the run length.
        :param run_length: The run length to set.
        """
        if run_length < 0:
            raise NegativeRunLength("Run length cannot be less than 0")

        if run_length > len(self.raw_bytes):
            run_length = len(self.raw_bytes)
            raise ChangeRunLength(f"Run length is too big, change to {run_length}", run_length)

        self._run_length = run_length

    @property
    def file_name(self) -> str:
        """
        Get the file name.
        :return: The file name.
        """
        return os.path.basename(self._full_path)

    @property
    def encoded_file_name(self):
        """
        Get the encoded file name.
        :return: The encoded file name.
        """
        return os.path.basename(self.file_name.encode("utf-8"))

    @property
    def good_compression(self) -> bool:
        """
        Check if the compression is good.
        :return: True if the compression is good, False otherwise.
        """
        if self._in_progress or self._bytes is None:
            return False

        return True

    @property
    def data_size(self) -> int:
        """
        Get the data size.
        :return: The data size.
        """
        return len(self._bytes)

    @property
    def start_time(self) -> Optional[float]:
        """Getter for the compression start time."""
        return self._compression_start_time

    @start_time.setter
    def start_time(self, value: float) -> None:
        """Setter for the compression start time."""
        self._compression_start_time = value

    @property
    def end_time(self) -> Optional[float]:
        """Getter for the compression end time."""
        return self._compression_end_time

    @end_time.setter
    def end_time(self, value: float) -> None:
        """Setter for the compression end time."""
        self._compression_end_time = value

    @property
    def total_size(self) -> int:
        """
        Get the total size.
        :return: The total size.
        """
        return self.data_size + HEADER_SIZE

    @property
    def raw_size(self) -> int:
        """
        Get the raw size.
        :return: The raw size.
        """
        return len(self._raw_bytes)

    @property
    def full_path(self) -> str:
        """
        Get the full path.
        :return: The full path.
        """
        return self._full_path

    @property
    def modified_time(self) -> float:
        """
        Get the modified time.
        :return: The modified time.
        """
        return os.path.getmtime(self.full_path)

    @property
    def raw_header(self) -> bytes:
        """Gets the raw header bytes."""
        return self.header.to_bytes()

    @property
    def run_time(self) -> float:
        """Gets the compression time."""
        if self.start_time is None or self.end_time is None:
            return 0

        return self.end_time - self.start_time

    # Getter for header
    @property
    def header(self) -> Header:  # Assuming Header is a class
        """Gets the Header object."""
        if self._header is None or not self._compressed:
            raise DataError("Header cannot be created before compression is started and complete")

        return self._header

    @header.setter
    def header(self, val: Header):
        """
        Set the Header object.
        :param val: The Header object to set.
        """
        if not self._compressed:
            raise DataError("Cannot set header before compression is complete")

        self._header = val
        self._header.set_fields({
            DataHeaderFields.magic.name: self.magic,
            DataHeaderFields.size.name: self.header_size,
            DataHeaderFields.compression_time.name: self.run_time,
            DataHeaderFields.original_size.name: self._original_size,
            DataHeaderFields.compressed_size.name: self.total_size,
            DataHeaderFields.compression_type.name: self.compression_type,
            DataHeaderFields.file_name.name: self.encoded_file_name,
            DataHeaderFields.compressed_md5.name: self.compressed_md5,
            DataHeaderFields.last_modified.name: self.modified_time
        })

    @property
    def md5(self) -> bytes:
        """
        Get the MD5 hash.
        :return: The MD5 hash.
        """
        return bytes(md5(self._raw_bytes[:self._original_size]).digest())

    @property
    def compressed_md5(self) -> bytes:
        """
        Get the compressed MD5 hash.
        :return: The compressed MD5 hash.
        """
        if not self._compressed:
            raise DataError("Cannot return compressed md5 before compression is complete")

        return bytes(md5(self._bytes).digest())

    @property
    def magic(self) -> str:
        """Gets the magic value."""
        return DATA_MAGIC

    @property
    def header_size(self) -> int:
        """Gets the file size."""
        return HEADER_SIZE

    @property
    def compression_type(self) -> bytes:
        """Gets the compression type."""
        return b'rle'

    @property
    def raw_bytes(self) -> bytes:
        """Gets the raw bytes."""
        return self._raw_bytes

    @raw_bytes.setter
    def raw_bytes(self, value: bytes):
        """Sets the raw bytes."""
        self._raw_bytes = bytearray(value)

    def initialize_compression(self) -> bool:
        """
        Initialize the compression.
        :return: True if the initialization is successful, False otherwise.
        """
        if self._compressed:
            raise DataError("File is already compressed")

        self.in_progress = True

        self._byte_index = 0
        self._bytes = bytearray()

        self.start_time = time.time()

        return True

    @property
    def pad_size(self) -> int:
        """
        Get the pad size.
        :return: The pad size.
        """
        if self.run_length == 0:
            return 0

        return self.run_length - len(self.raw_bytes) % self.run_length

    def pad(self) -> None:
        """
        Pad the raw bytes.
        """
        self.raw_bytes += bytearray([Data.PAD] * self.pad_size)

    def distribute_chunks(self) -> List[bytes]:
        """
        Distribute the raw bytes into chunks.
        :return: A list of chunks.
        """
        chunk_size = 1000 - (1000 % self.run_length)
        chunk_size = min(chunk_size, len(self.raw_bytes))

        chunks = []
        for i in range(0, self.raw_size, chunk_size):
            chunks.append(self.raw_bytes[i:i + chunk_size])

        assert(sum([len(chunk) for chunk in chunks]) == self.raw_size)
        return chunks

    def compress(self) -> bool:
        """
        Compress the raw bytes.
        :return: True if the compression is successful, False otherwise.
        """
        if self._compressed:
            raise DataError("File is already compressed")

        try:
            if not self.initialize_compression() or self._byte_index is None:
                raise DataError("file initialization failed")

            self.pad()

            chunks = self.distribute_chunks()
            run_length = self.run_length

            with Pool(processes=min(4, len(chunks))) as pool:
                compressed_chunks = pool.starmap(process_chunk, zip(chunks, [run_length] * len(chunks)))
                self.bytes = b"".join(compressed_chunks)

            return True

        finally:
            self.end_compression()
            self.create_header()

    def to_file(self) -> bytes:
        """
        Convert the compressed data to bytes.
        :return: The compressed data as bytes.
        """
        if not self.good_compression or self.in_progress or not self._compressed:
            raise DataError("Cannot return bytes while compression is in progress/failed/not started.")

        return bytes(self.header.to_bytes() + self._bytes)

    def end_compression(self) -> None:
        """
        End the compression.
        """
        self.in_progress = False
        self._byte_index = 0

        if self.good_compression:
            self._compressed = True

        self.end_time = time.time()

    def create_header(self) -> None:
        """
        Create the header.
        """
        if not self.good_compression:
            raise DataError("Cannot create header while compression is in progress")

        self.header = Header(HEADER_SIZE, HEADER_FIELDS)
