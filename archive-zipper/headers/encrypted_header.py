from enum import Enum

# Define the size of an integer in bytes
INT_SIZE = 4
# Define the size of a word in bytes
WORD = 2

# Define the magic string for the encrypted header
ENCRYPTED_MAGIC = b'encd'

# Define the sizes of the fields in the encrypted header
MAGIC_FIELD = len(ENCRYPTED_MAGIC)
HEADER_SIZE_FIELD = INT_SIZE
CHUNK_SIZE = INT_SIZE
PADDED_SIZE = INT_SIZE

# Calculate the total size of the encrypted header
ENCRYPTED_HEADER_SIZE = sum([MAGIC_FIELD, HEADER_SIZE_FIELD, CHUNK_SIZE])

class EncryptedHeader(Enum):
    """
    Enum for the fields in the encrypted header.
    """
    magic = 0
    header_size = 1
    chunk_size = 2


# Define the fields in the encrypted header and their sizes and types
ENCRYPTED_HEADER_FIELDS = {
    EncryptedHeader.magic.name: (MAGIC_FIELD, str),
    EncryptedHeader.header_size.name: (HEADER_SIZE_FIELD, int),
    EncryptedHeader.chunk_size.name: (CHUNK_SIZE, int)
}
