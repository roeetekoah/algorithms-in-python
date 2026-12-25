from typing import Any


def play_hanoi(hanoi: Any, n: int, src: Any, dest: Any, temp: Any) -> None:
    """
    Solve the Tower of Hanoi recursively.
    :param hanoi: An object implementing move(source, destination)
    :param n: The number of disks to play the game with
    :param src: The object representing the source pole
    :param dest: The object representing the destination pole
    :param temp: The object representing the auxiliary pole
    :return: None
    """
    if n < 1:
        return

    play_hanoi(hanoi, n - 1, src, temp, dest)

    # Making the move for this turn
    hanoi.move(src, dest)

    # Continuing on to the next turns
    play_hanoi(hanoi, n - 1, temp, dest, src)
