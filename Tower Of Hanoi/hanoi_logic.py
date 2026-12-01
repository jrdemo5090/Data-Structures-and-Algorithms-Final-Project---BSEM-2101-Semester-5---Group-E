from __future__ import annotations

ROD_NAMES = ("Source", "Auxiliary", "Destination")

MAX_VISUAL_DISKS = 12
MAX_CALCULATOR_DISKS = 1000


def validate_positive_integer(
    value: object,
    *,
    maximum: int | None = None,
    field_name: str = "Number of disks",
) -> int:
    """Return a positive whole number or raise a user-friendly ValueError."""
    if value is None:
        raise ValueError(f"{field_name} cannot be empty.")

    text = str(value).strip()
    if not text:
        raise ValueError(f"{field_name} cannot be empty.")

    if not text.isascii() or not text.isdigit():
        raise ValueError(f"{field_name} must be a positive whole number.")

    number = int(text)
    if number < 1:
        raise ValueError(f"{field_name} must be greater than zero.")

    if maximum is not None and number > maximum:
        raise ValueError(f"{field_name} must be between 1 and {maximum}.")

    return number


def hanoi(
    n: int,
    source: str = "Source",
    destination: str = "Destination",
    auxiliary: str = "Auxiliary",
) -> list[tuple[int, str, str]]:
    """Generate Tower of Hanoi moves recursively.

    Each returned tuple has the form ``(disk_number, source_rod,
    destination_rod)``.  Disk 1 is the smallest disk and disk ``n`` is the
    largest disk.
    """
    if isinstance(n, bool) or not isinstance(n, int):
        raise ValueError("The number of disks must be a whole number.")
    if n < 1:
        raise ValueError("The number of disks must be at least 1.")

    moves: list[tuple[int, str, str]] = []

    def solve(k: int, src: str, dst: str, aux: str) -> None:
        """Move k disks from ``src`` to ``dst`` using ``aux`` as spare."""
        if k == 1:
            # Base case: the smallest remaining disk moves directly.
            moves.append((1, src, dst))
            return

        # Move k-1 disks out of the way, move disk k, then restore them.
        solve(k - 1, src, aux, dst)
        moves.append((k, src, dst))
        solve(k - 1, aux, dst, src)

    solve(n, source, destination, auxiliary)
    return moves


def total_moves(n: int) -> int:
    """Return the minimum number of moves for ``n`` disks: 2^n - 1."""
    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
        raise ValueError("The number of disks must be a non-negative integer.")
    return (1 << n) - 1


def initial_rods(n: int) -> dict[str, list[int]]:
    """Return all disks stacked on Source, ordered from bottom to top."""
    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
        raise ValueError("The number of disks must be a non-negative integer.")

    return {
        "Source": list(range(n, 0, -1)),
        "Auxiliary": [],
        "Destination": [],
    }


def final_rods(n: int) -> dict[str, list[int]]:
    """Return the expected solved arrangement with all disks on Destination."""
    rods = {name: [] for name in ROD_NAMES}
    rods["Destination"] = list(range(n, 0, -1))
    return rods


def apply_move(
    rods: dict[str, list[int]],
    disk: int,
    source: str,
    destination: str,
) -> None:
    """Apply one legal move to a rod model.

    Rod lists are stored from bottom to top.  Disk 1 is smallest, so a disk may
    only be placed on an empty rod or on a larger-numbered disk.
    """
    if source not in rods or destination not in rods:
        raise ValueError("Unknown rod name.")
    if not rods[source] or rods[source][-1] != disk:
        raise ValueError(f"Disk {disk} is not on top of {source}.")
    if rods[destination] and disk >= rods[destination][-1]:
        raise ValueError(f"Disk {disk} cannot be placed on a smaller disk.")

    rods[source].pop()
    rods[destination].append(disk)


def simulate_moves(n: int) -> dict[str, list[int]]:
    """Run the recursive move list against the rod model and return final rods."""
    rods = initial_rods(n)
    for disk, source, destination in hanoi(n):
        apply_move(rods, disk, source, destination)
    return rods
