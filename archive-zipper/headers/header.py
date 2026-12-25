from typing import Tuple, List, Dict

from headers.field import Field, FieldsType

PADDING = b'\0'

class HeaderError(Exception):
    """
    Custom exception for header-related errors with an error code.
    """
    def __init__(self, message: str, error_code: int = 0) -> None:
        super().__init__(message)
        self.error_code = error_code

class Header(object):
    """
    Class for handling headers in a file.
    """
    def __init__(self, size: int, fields: FieldsType):
        """
        Initialize the Header.
        :param size: Size of the header in bytes.
        :param fields: Fields in the header.
        """
        self._raw_bytes = None
        self._size = size
        self._fields = Header.create_fields(fields)

    @property
    def fields_names(self) -> List[str]:
        """
        Get the names of the fields in the header.
        :return: List of field names.
        """
        return [field.name for field in self._fields]

    def from_bytes(self, raw_bytes):
        """
        Populate the fields in the header from raw bytes.
        :param raw_bytes: The raw bytes to populate from.
        """
        byte_ind = 0

        for ind, field in enumerate(self._fields):
            self._fields[ind].value = raw_bytes[byte_ind:byte_ind + field.size]
            self._fields[ind].try_cast()

            byte_ind += field.size

    def to_bytes(self):
        """
        Convert the header to bytes.
        :return: The header as bytes.
        """
        header_bytes = bytearray()
        for field in self.fields:
            header_bytes += bytearray(field.to_bytes())

        self._raw_bytes = header_bytes
        return header_bytes

    def set_fields(self, fields: Dict) -> None:
        """
        Set the values of the fields in the header.
        :param fields: A dictionary of field names and their values.
        """
        for name, val in fields.items():
            if name not in self.fields_names:
                raise HeaderError("Invalid field name in set_fields")

            self.get_field_by_name(name).value = val

    @classmethod
    def create_fields(cls, fields: FieldsType):
        """
        Create Field objects from a dictionary of field names, sizes, and types.
        :param fields: A dictionary of field names, sizes, and types.
        :return: A list of Field objects.
        """
        return [Field(name, size, field_type) for name, (size, field_type) in fields.items()]

    @property
    def size(self):
        """
        Get the size of the header.
        :return: The size of the header.
        """
        return self._size

    @property
    def fields(self):
        """
        Get the fields in the header.
        :return: The fields in the header.
        """
        return self._fields

    def get_field_by_name(self, name):
        """
        Get a field in the header by its name.
        :param name: The name of the field.
        :return: The field with the given name, or None if no such field exists.
        """
        for field in self.fields:
            if field.name != name:
                continue

            return field

        return None
