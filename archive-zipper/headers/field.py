from typing import Any, Tuple
import struct

from general.byte_ops import ENDIANNESS

FieldsType = dict[str, Tuple[int, type]]

PADDING = b'\0'


class FieldError(Exception):
    """
    Custom exception for header-related errors with an error code.
    """
    def __init__(self, message: str, error_code: int = 0) -> None:
        super().__init__(message)
        self.error_code = error_code

class Field:
    """
    Class for handling fields in a header.
    """
    def __init__(self, name: str, size: int, field_type: type) -> None:
        """
        Initialize the Field.
        :param name: Name of the field.
        :param size: Size of the field in bytes.
        :param field_type: Type of the field.
        """
        self._name: str = name
        self._size: int = size
        self._field_type: type = field_type
        self._value: Any = None

    @property
    def t_value(self):
        """
        Get the value of the field, cast to its type.
        :return: The value of the field, cast to its type.
        """
        return self.try_cast()

    @property
    def name(self) -> str:
        """Getter for name"""
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        """Setter for name"""
        self._name = value

    @property
    def size(self) -> int:
        """Getter for size"""
        return self._size

    @size.setter
    def size(self, value: int) -> None:
        """Setter for size"""
        self._size = value

    @property
    def field_type(self) -> type:
        """Getter for field_type"""
        return self._field_type

    @field_type.setter
    def field_type(self, value: type) -> None:
        """Setter for field_type"""
        self._field_type = value

    @property
    def value(self) -> Any:
        """Getter for value"""
        return self._value

    @value.setter
    def value(self, new_value: Any) -> None:
        """Setter for value"""
        self._value = new_value

    def try_cast(self):
        """
        Try to cast the value of the field to its type.
        :return: The value of the field, cast to its type, or None if casting failed.
        """
        if self.value is None:
            return

        try:
            if self.field_type == bytes:
                return self.value

            if self.field_type == str:
                return self.value.strip(b'\0').decode("utf-8")

            if self.field_type == int:
                return int.from_bytes(self.value, ENDIANNESS)

            if self.field_type == float:
                return struct.unpack('f', self.value)[0]

            raise TypeError

        except (ValueError, TypeError, struct.error):
            print("Unknown type or value error in try_cast for field: ", self.name)
            return None

    def to_bytes(self) -> bytes:
        """
        Convert the value of the field to bytes.
        :return: The value of the field as bytes.
        """
        if isinstance(self.value, bytes):
            return self.add_padding(self.value)

        if self.field_type == str:
            return self.add_padding(self.str_to_bytes())
        elif self.field_type == int:
            return self.value.to_bytes(self.size, byteorder=ENDIANNESS)
        elif self.field_type == float:
            return self.add_padding(bytes(struct.pack("f", self.value)))

        raise FieldError(f"Corrupted field: {self.name}, value: {self.value}")

    def str_to_bytes(self) -> bytes:
        """
        Convert a string value to bytes.
        :return: The string value as bytes.
        """
        if not isinstance(self.value, bytes):
            value_bytes = self.value.encode("utf-8")
        else:
            value_bytes = self.value

        return value_bytes

    def add_padding(self, value_bytes: bytes):
        """
        Add padding to a value in bytes.
        :param value_bytes: The value in bytes.
        :return: The value with added padding.
        """
        padding = self.size - len(value_bytes)

        if padding < 0:
            raise FieldError("Negative padding")

        bytes_val = value_bytes
        bytes_val += PADDING * padding

        return bytes_val
