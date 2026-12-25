"""Check every move, the final stack and the optimal move count."""
from hanoi import play_hanoi


class Board:
    def __init__(self, n):
        self.pegs = {"A": list(range(n, 0, -1)), "B": [], "C": []}
        self.moves = 0

    def move(self, src, dest):
        disk = self.pegs[src].pop()
        target = self.pegs[dest]
        assert not target or disk < target[-1]
        self.moves += 1
        target.append(disk)


def main():
    for n in (0, 1, 3, 7):
        board = Board(n)
        play_hanoi(board, n, "A", "C", "B")
        assert board.pegs["C"] == list(range(n, 0, -1))
        assert board.moves == 2**n - 1
        print(f"{n} disks in {board.moves} moves")


if __name__ == "__main__":
    main()
