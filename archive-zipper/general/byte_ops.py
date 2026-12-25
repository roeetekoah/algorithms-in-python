from datetime import datetime
from typing import Tuple, Literal

# Define the endianness for byte operations
ENDIANNESS: Literal['little', 'big'] = "little"
# Define the maximum count for compression
COMPRESSION_MAX_COUNT = 1
# Define the maximum run count
MAX_RUN_COUNT = 255

def concat_byte(bytes_to_concat: bytearray, count: int) -> bytearray:
    """
    Concatenate a bytearray for a given count.
    :param bytes_to_concat: The bytearray to concatenate.
    :param count: The number of times to concatenate.
    :return: The concatenated bytearray.
    """
    bytes_arr = bytearray()
    for i in range(count):
        bytes_arr += bytes_to_concat

    return bytes_arr


def datetime_from_timestamp(timestamp_val: float) -> datetime:
    """
    Convert a timestamp to a datetime object.
    :param timestamp_val: The timestamp to convert.
    :return: The datetime object.
    """
    return datetime.fromtimestamp(timestamp_val)

def bytes_to_size_str(size_in_bytes):
    """
    Convert a size in bytes to a string representation in KB or MB.
    :param size_in_bytes: The size in bytes.
    :return: The size as a string in KB or MB.
    """
    sz_val = size_in_bytes * 0.000001
    if sz_val > 1:
        return f"{sz_val:.2f} MB"

    sz_val = size_in_bytes * 0.001
    return f"{sz_val:.2f} KB"

def count_run(chunk, byte_index, run_length) -> tuple[int, int]:
    """
    Count the run of a byte sequence in a chunk.
    :param chunk: The chunk to count the run in.
    :param byte_index: The index to start the run count.
    :param run_length: The length of the run.
    :return: The index after the run and the count of the run.
    """
    count: int = 1

    run_base = chunk[byte_index: byte_index + run_length]

    curr_run_ind = byte_index + (count * run_length)
    curr_run = chunk[curr_run_ind: curr_run_ind + run_length]

    while curr_run_ind < len(chunk):
        if run_base != curr_run or count == MAX_RUN_COUNT:
            break

        curr_run_ind = byte_index + (count * run_length)
        curr_run = chunk[curr_run_ind: curr_run_ind + run_length]
        count += 1

    return curr_run_ind, max(count - 1, 1)

def process_chunk(chunk, run_length):
    """
    Process a chunk for compression.
    :param chunk: The chunk to process.
    :param run_length: The length of the run for compression.
    :return: The compressed chunk.
    """
    byte_index = 0
    compressed_chunk = bytearray()

    while byte_index < len(chunk):
        run_bytes = chunk[byte_index: byte_index + run_length]

        byte_index, count = count_run(chunk, byte_index, run_length)

        compressed_chunk += count.to_bytes(COMPRESSION_MAX_COUNT, ENDIANNESS)
        compressed_chunk += bytearray(run_bytes)

    return compressed_chunk
