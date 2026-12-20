"""Chain of Responsibility: each tray hands out what it can and passes the rest to the next tray."""

from __future__ import annotations


class AtmError(Exception):
    pass


class InsufficientFundsError(AtmError):
    """The ATM holds less money than requested."""


class CannotDispenseError(AtmError):
    """There is enough money, but the amount cannot be made from the notes left."""


class Tray:
    """One handler of the chain: notes of a single denomination."""

    def __init__(self, denomination: int, count: int):
        if denomination <= 0 or count < 0:
            raise ValueError("denomination must be positive and count non-negative")
        self.denomination = denomination
        self.count = count
        self.next: Tray | None = None

    def set_next(self, tray: Tray) -> Tray:
        """Link the next handler and return it (so that a.set_next(b).set_next(c) works)."""
        self.next = tray
        return tray

    def plan(self, amount: int) -> dict[int, int]:
        """Return {denomination: notes} for ``amount`` without touching the counts.

        Take what you can from this tray and pass the rest to ``self.next``.
        Raise CannotDispenseError if the chain cannot make the amount.
        Greedy first, with backtracking: if the rest of the chain cannot make what is left,
        try again with one note fewer from this tray.
        """
        if amount == 0:
            return {}
        for notes in range(min(self.count, amount // self.denomination), -1, -1):
            rest = amount - notes * self.denomination
            mine = {self.denomination: notes} if notes else {}
            if rest == 0:
                return mine
            if self.next is None:
                continue
            try:
                return {**mine, **self.next.plan(rest)}
            except CannotDispenseError:
                continue
        raise CannotDispenseError(f"cannot make {amount} from the notes left")


class ATM:
    """Builds the chain of trays, largest denomination first.

    withdraw() is all or nothing: on any error no note leaves the ATM.
    """

    def __init__(self, cash: dict[int, int]):
        self.trays = [Tray(d, c) for d, c in sorted(cash.items(), reverse=True)]
        for current, nxt in zip(self.trays, self.trays[1:]):
            current.set_next(nxt)
        self.head: Tray | None = self.trays[0] if self.trays else None

    @property
    def balance(self) -> int:
        return sum(t.denomination * t.count for t in self.trays)

    def notes(self) -> dict[int, int]:
        return {t.denomination: t.count for t in self.trays}

    def withdraw(self, amount: int) -> dict[int, int]:
        if amount <= 0:
            raise ValueError("amount must be positive")
        if amount > self.balance:
            raise InsufficientFundsError(f"requested {amount}, the ATM holds {self.balance}")
        if self.head is None:
            raise CannotDispenseError(f"cannot make {amount}")
        plan = self.head.plan(amount)  # raises before anything is taken out
        for tray in self.trays:
            tray.count -= plan.get(tray.denomination, 0)
        return plan
