from enum import Enum

from headers.header_sizes import *

# Define the magic string for the data header
DATA_MAGIC = b'data'

# Define the sizes of the fields in the data header
MAGIC_FIELD = len(DATA_MAGIC)
HEADER_SIZE_FIELD = INT_SIZE
COMPRESSION_TIME_FIELD = INT_SIZE
MODIFICATION_TIME = INT_SIZE
ORIGINAL_SIZE_FIELD = INT_SIZE
COMPRESSED_SIZE_FIELD = INT_SIZE
COMPRESSION_TYPE_FIELD = 4
FILE_NAME_FIELD = 30
COUNT_FIELD_SIZE = 1

class DataHeaderFields(Enum):
    """
    Enum for the fields in the data header.
    """
    magic = 1
    size = 2
    compression_time = 3
    original_size = 4
    compressed_size = 5
    compression_type = 6
    file_name = 7
    file_md5 = 8
    compressed_md5 = 9
    last_modified = 10


# Define the fields in the data header and their sizes and types
HEADER_FIELDS = {
    DataHeaderFields.magic.name: (MAGIC_FIELD, str),
    DataHeaderFields.size.name: (HEADER_SIZE_FIELD, int),
    DataHeaderFields.compression_time.name: (COMPRESSION_TIME_FIELD, float),
    DataHeaderFields.original_size.name: (ORIGINAL_SIZE_FIELD, int),
    DataHeaderFields.compressed_size.name: (COMPRESSED_SIZE_FIELD, int),
    DataHeaderFields.compression_type.name: (COMPRESSION_TYPE_FIELD, str),
    DataHeaderFields.file_name.name: (FILE_NAME_FIELD, str),
    DataHeaderFields.compressed_md5.name: (MD5, int),
    DataHeaderFields.last_modified.name: (MODIFICATION_TIME, float)
}

# Calculate the total size of the data header
HEADER_SIZE = sum([x[0] for x in HEADER_FIELDS.values()])
