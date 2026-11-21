"""PCG32 stream of the R4 determinism contract (same algorithm and test vectors as L34 Seedworks).

Generators never use Python's `random`: every draw comes from `Pcg32.for_asset(seed, asset_id)`.
"""
from __future__ import annotations

MASK64 = (1 << 64) - 1
MASK32 = (1 << 32) - 1


def fnv1a64(text: str) -> int:
    h = 0xCBF29CE484222325
    for b in text.encode("ascii"):
        h ^= b
        h = (h * 0x100000001B3) & MASK64
    return h


def splitmix64(state: int) -> tuple[int, int]:
    """Returns (new_state, output)."""
    state = (state + 0x9E3779B97F4A7C15) & MASK64
    z = state
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK64
    return state, z ^ (z >> 31)


class Pcg32:
    """PCG32 XSH-RR, seeded like O'Neill's pcg32_srandom_r(initstate, initseq)."""

    __slots__ = ("state", "inc")

    def __init__(self, initstate: int, initseq: int) -> None:
        self.state = 0
        self.inc = ((initseq << 1) | 1) & MASK64
        self._step()
        self.state = (self.state + initstate) & MASK64
        self._step()

    @classmethod
    def for_asset(cls, seed: int, asset_id: str) -> "Pcg32":
        """One stream per (seed, asset id) — R4 §3.1 with the asset id as generator id."""
        if not 0 <= seed <= MASK64:
            raise ValueError("seed must be an unsigned 64-bit integer")
        s = seed ^ fnv1a64(asset_id)
        s, a = splitmix64(s)
        s, b = splitmix64(s)
        return cls(a, b)

    def _step(self) -> None:
        self.state = (self.state * 6364136223846793005 + self.inc) & MASK64

    def next_u32(self) -> int:
        old = self.state
        self._step()
        xorshifted = (((old >> 18) ^ old) >> 27) & MASK32
        rot = old >> 59
        return ((xorshifted >> rot) | (xorshifted << ((32 - rot) & 31))) & MASK32

    def bounded(self, n: int) -> int:
        """Uniform integer in [0, n), Lemire's method with rejection (1 <= n < 2^32)."""
        if not 1 <= n <= MASK32:
            raise ValueError("bounded(n) needs 1 <= n < 2^32")
        x = self.next_u32()
        m = x * n
        low = m & MASK32
        if low < n:
            t = ((1 << 32) - n) % n
            while low < t:
                x = self.next_u32()
                m = x * n
                low = m & MASK32
        return m >> 32

    def range(self, lo: int, hi: int) -> int:
        """Inclusive integer range."""
        return lo + self.bounded(hi - lo + 1)

    def chance(self, pct: int) -> bool:
        return self.bounded(100) < pct

    def uniform(self, lo: float, hi: float) -> float:
        """Float in [lo, hi] on a grid of 10^-6 of the span (deterministic across platforms)."""
        return lo + (hi - lo) * (self.bounded(1_000_001) / 1_000_000)

    def jitter(self, value: float, amount: float) -> float:
        return value + self.uniform(-amount, amount)

    def choice(self, items):
        return items[self.bounded(len(items))]

    def shuffle(self, items: list) -> None:
        for i in range(len(items) - 1, 0, -1):
            j = self.bounded(i + 1)
            items[i], items[j] = items[j], items[i]
