from functools import wraps
from time import time

from general.byte_ops import datetime_from_timestamp

def timing(f):
    """
    Decorator for timing a function.
    :param f: The function to time.
    :return: The time taken and the result of the function.
    """
    @wraps(f)
    def wrap(*args, **kw):
        ts = time()  # Start time
        result = f(*args, **kw)  # Execute function
        te = time()  # End time

        te_formatted = f"%2.4f" % (te - ts)  # Format time taken
        return te_formatted, result  # Return time taken and result

    return wrap

def timestamp_to_seconds_str(ts: float) -> str:
    """
    Convert a timestamp to a string representation in seconds.
    :param ts: The timestamp to convert.
    :return: The timestamp as a string in seconds.
    """
    comp_time = datetime_from_timestamp(ts)  # Convert timestamp to datetime
    return comp_time.strftime("%S.%f")[:-3] + " seconds"  # Format datetime to string in seconds
