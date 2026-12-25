from enum import Enum

from headers.header_sizes import *

# Define the magic string for the archive header
MAGIC = b'ROEE_RLE'

# Define the sizes of the fields in the archive header
MAGIC_FIELD = len(MAGIC)
HEADER_SIZE_FIELD = INT_SIZE
ARCHIVE_SIZE_FIELD = INT_SIZE * 2
NUMBER_OF_FILES = WORD
BYTE = 1

# Define the sizes of the hash fields in the archive header
SHA_256 = 32
MD5 = 16

# Define the maximum size of the string fields in the archive header
STR_MAX = 30

class ArchiveHeader(Enum):
    """
    Enum for the fields in the archive header.
    """
    magic = 0
    size = 1
    archive_size = 2
    number_of_files = 3
    total_compression_time = 4
    archive_name = 5
    encrypted = 6
    run_length = 7
    root_dir = 8


# Define the fields in the archive header and their sizes and types
HEADER_FIELDS = {
    ArchiveHeader.magic.name: (MAGIC_FIELD, str),
    ArchiveHeader.size.name: (HEADER_SIZE_FIELD, int),
    ArchiveHeader.archive_size.name: (ARCHIVE_SIZE_FIELD, int),
    ArchiveHeader.number_of_files.name: (NUMBER_OF_FILES, int),
    ArchiveHeader.total_compression_time.name: (INT_SIZE, float),
    ArchiveHeader.archive_name.name: (STR_MAX, str),
    ArchiveHeader.encrypted.name: (SHA_256, int),
    ArchiveHeader.run_length.name: (BYTE, int),
    ArchiveHeader.root_dir.name: (STR_MAX, str)
}

# Calculate the total size of the archive header
HEADER_SIZE = sum([x[0] for x in HEADER_FIELDS.values()])

# Define the mode for reading binary files
READ_BINARY = "rb"
# Define the extension for the archive files
EXTENSION = '.rzip'  # For Roee Zip
