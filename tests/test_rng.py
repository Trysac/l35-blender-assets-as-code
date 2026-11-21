"""PCG32 must match L34 Seedworks bit for bit (same vectors as its C# and C++ tests)."""

import pytest

from tk_assets.rng import Pcg32, fnv1a64, splitmix64


def test_pcg32_reference_vector():
    p = Pcg32(42, 54)  # pcg32-demo: pcg32_srandom_r(&rng, 42u, 54u)
    assert [p.next_u32() for _ in range(6)] == [0xA15C02B7, 0x7B47F409, 0xBA1D3330, 0x83D2F293, 0xBFA4784B, 0xCBED606E]


def test_splitmix_and_fnv_vectors():
    s, a = splitmix64(0)
    s, b = splitmix64(s)
    assert (a, b) == (0xE220A8397B1DCDAF, 0x6E789E6AA1B965F4)
    assert fnv1a64("") == 0xCBF29CE484222325
    assert fnv1a64("foobar") == 0x85944171F73967E8


def test_streams_depend_on_seed_and_id():
    assert Pcg32.for_asset(42, "maze.wilson").next_u32() == Pcg32.for_asset(42, "maze.wilson").next_u32()
    assert Pcg32.for_asset(1, "A").next_u32() != Pcg32.for_asset(1, "B").next_u32()
    assert Pcg32.for_asset(1, "A").next_u32() != Pcg32.for_asset(2, "A").next_u32()


def test_bounded_range_uniform_and_errors():
    p = Pcg32(1, 2)
    seen = set()
    for _ in range(2000):
        v = p.bounded(7)
        assert 0 <= v < 7
        seen.add(v)
    assert seen == set(range(7))
    assert all(-3 <= p.range(-3, 3) <= 3 for _ in range(200))
    assert all(0.5 <= p.uniform(0.5, 0.6) <= 0.6 for _ in range(200))
    assert all(p.bounded(0x80000001) < 0x80000001 for _ in range(200))
    with pytest.raises(ValueError):
        p.bounded(0)
    with pytest.raises(ValueError):
        Pcg32.for_asset(-1, "x")


def test_shuffle_choice_chance_jitter():
    p = Pcg32(3, 4)
    a = list(range(10))
    p.shuffle(a)
    assert sorted(a) == list(range(10))
    assert p.choice(["x", "y"]) in ("x", "y")
    assert isinstance(p.chance(50), bool)
    assert 0.9 <= p.jitter(1.0, 0.1) <= 1.1
