"""Time utilities."""

import time

MILLISECONDS_PER_SECOND = 1000


def calculate_duration_in_milliseconds(
    start_time: float,
    precision: int = 2,
) -> float:
    """Calculate the time elapsed since a start time, in milliseconds.

    Args:
        start_time: The start time, as returned by 'time.perf_counter()'.
        precision: The number of decimal places to keep.

    Returns:
        The elapsed time in milliseconds.
    """
    # 'time.perf_counter()' never goes backwards. 'time.time()' follows the system clock, which drifts, so the
    # machine corrects it now and then against a time server. A correction that sets the clock back would
    # make the duration too short, even negative.
    return round(
        number=(time.perf_counter() - start_time) * MILLISECONDS_PER_SECOND,
        ndigits=precision,
    )
