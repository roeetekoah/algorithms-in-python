class DataError(Exception):
    """
    Exception for errors related to RLE (Run Length Encoding) file operations.
    """

    def __init__(self, message="An error occurred with the RLE file operation.", error=None):
        """
        Initialize the DataError exception.
        :param message: The error message.
        :param error: The error details.
        """
        self.message = message
        self.error = error
        super().__init__(self.message)


class DataCorruptionError(DataError):
    """
    Exception for errors related to data corruption.
    """

    def __init__(self, message="", error=None):
        """
        Initialize the DataCorruptionError exception.
        :param message: The error message.
        :param error: The error details.
        """
        self.message = message
        self.error = error
        super().__init__(self.message)


class DataHeaderCorruption(DataCorruptionError):
    """
    Exception for errors related to data header corruption.
    """

    def __init__(self, message="", error=None):
        """
        Initialize the DataHeaderCorruption exception.
        :param message: The error message.
        :param error: The error details.
        """
        self.message = message
        self.error = error
        super().__init__(self.message)


class DataCompressedCorruption(DataCorruptionError):
    """
    Exception for errors related to compressed data corruption.
    """

    def __init__(self, message="", error=None):
        """
        Initialize the DataCompressedCorruption exception.
        :param message: The error message.
        :param error: The error details.
        """
        self.message = message
        self.error = error
        super().__init__(self.message)


class DataDecompressedCorruption(DataCorruptionError):
    """
    Exception for errors related to decompressed data corruption.
    """

    def __init__(self, message="", error=None):
        """
        Initialize the DataDecompressedCorruption exception.
        :param message: The error message.
        :param error: The error details.
        """
        self.message = message
        self.error = error
        super().__init__(self.message)


class DataSizesMismatchError(DataError):
    """
    Exception for errors related to mismatch in data sizes.
    """

    def __init__(self, message="", error=None):
        """
        Initialize the DataSizesMismatchError exception.
        :param message: The error message.
        :param error: The error details.
        """
        self.message = message
        self.error = error
        super().__init__(self.message)


class Data(object):
    """
    Class for handling data operations.
    """

    PAD = 0

    def __init__(self, raw_bytes: bytes) -> None:
        """
        Initialize the Data object.
        :param raw_bytes: The raw bytes of the data.
        """
        if not Data.validate(raw_bytes):
            raise DataError("File is empty.")

        self._raw_bytes = bytearray(raw_bytes)
        self._bytes = bytearray()

        self._in_progress: bool = False

    @property
    def bytes(self) -> bytes:
        """
        Get the bytes of the data.
        :return: The bytes of the data.
        """
        return self._bytes

    @bytes.setter
    def bytes(self, val: bytes):
        """
        Set the bytes of the data.
        :param val: The bytes to set.
        """
        self._bytes = bytearray(val)

    @property
    def in_progress(self) -> bool:
        """
        Get the progress status of the data operation.
        :return: The progress status.
        """
        return self._in_progress

    @in_progress.setter
    def in_progress(self, value: bool) -> None:
        """
        Set the progress status of the data operation.
        :param value: The progress status to set.
        """
        self._in_progress = value

    @property
    def raw_length(self) -> int:
        """
        Get the length of the raw bytes.
        :return: The length of the raw bytes.
        """
        return len(self._raw_bytes)

    @classmethod
    def validate(cls, raw_bytes):
        """
        Validate the raw bytes.
        :param raw_bytes: The raw bytes to validate.
        :return: True if the raw bytes are valid, False otherwise.
        """
        if raw_bytes is None:
            return False

        return True

    def unpad(self, pad_size: int) -> None:
        """
        Remove padding from the raw bytes.
        :param pad_size: The size of the padding to remove.
        """
        self.bytes = self.bytes[:len(self.bytes) - pad_size]
