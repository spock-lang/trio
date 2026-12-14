from __future__ import annotations

import math
import pytest

import trio
from trio.testing import MockClock


def test_mock_clock_rejects_infinite_rate() -> None:
    """MockClock(rate=inf) produces NaN via inf * 0.0 when real time has not advanced
    and deadlocks trio.run()."""
    with pytest.raises(ValueError, match="finite"):
        MockClock(rate=math.inf)

    clock = MockClock()
    with pytest.raises(ValueError, match="finite"):
        clock.rate = math.inf
    assert clock.rate == 0.0
    assert math.isfinite(clock.current_time())


def test_mock_clock_rejects_infinite_jump() -> None:
    """MockClock.jump(inf) poisons current_time() with inf, causing
    deadline_to_sleep_time(inf) to return NaN and deadlocking trio.sleep()."""
    clock = MockClock(rate=1.0)
    with pytest.raises(ValueError, match="finite"):
        clock.jump(math.inf)
    assert math.isfinite(clock.current_time())

    # Overflowing to inf via repeated large jumps must also be rejected
    clock.jump(1e308)
    with pytest.raises(ValueError, match="finite"):
        clock.jump(1e308)
    assert math.isfinite(clock.current_time())
