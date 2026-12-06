"""An automation that loops must not flood the broker and the console: an order
identical to the last one is dropped, and an order of a key changing faster
than the pace is refused."""

from __future__ import annotations

from unittest.mock import patch

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
import pytest

from custom_components.boreale.const import ORDER_BURST, ORDER_DUPLICATE_WINDOW, ORDER_WINDOW, WRITE_TIMER

from .conftest import BASE

TOPIC = f"{BASE}/limit_mon/set"


@pytest.fixture
def clock():
    """The pace's clock, which the test moves."""
    now = [100.0]
    with patch("custom_components.boreale.coordinator.order_clock", side_effect=lambda: now[0]):
        yield now


def _sent(mqtt_mock, topic: str = TOPIC) -> list[str]:
    return [c.args[1] for c in mqtt_mock.async_publish.call_args_list if c.args[0] == topic]


async def test_same_order_dropped(hass: HomeAssistant, setup, mqtt_mock, clock, caplog) -> None:
    """The same value again, inside the pace: nothing more goes out, no error."""
    console = setup.runtime_data
    await console.async_order("limit_mon", WRITE_TIMER, "90")
    await console.async_order("limit_mon", WRITE_TIMER, "90")
    clock[0] += ORDER_DUPLICATE_WINDOW / 2
    await console.async_order("limit_mon", WRITE_TIMER, "90")
    assert _sent(mqtt_mock) == ["90"]
    assert "identical to the last one" in caplog.text


async def test_same_order_after_the_window(hass: HomeAssistant, setup, mqtt_mock, clock) -> None:
    """Later, the same value goes out again: the console may have been changed by hand."""
    console = setup.runtime_data
    await console.async_order("limit_mon", WRITE_TIMER, "90")
    clock[0] += ORDER_DUPLICATE_WINDOW
    await console.async_order("limit_mon", WRITE_TIMER, "90")
    assert _sent(mqtt_mock) == ["90", "90"]


async def test_one_shot_not_dropped(hass: HomeAssistant, setup, mqtt_mock, clock) -> None:
    """Bonus time adds up: two orders of the same value are two orders."""
    console = setup.runtime_data
    await console.async_order("add_bonus_time", WRITE_TIMER, "15")
    await console.async_order("add_bonus_time", WRITE_TIMER, "15")
    assert len(_sent(mqtt_mock, f"{BASE}/add_bonus_time/set")) == 2


async def test_burst_then_refused(hass: HomeAssistant, setup, mqtt_mock, clock, caplog) -> None:
    """A key flipping again and again: a few orders go out, then they are refused, said why, logged."""
    console = setup.runtime_data
    values = [str(30 + i) for i in range(ORDER_BURST)]
    for value in values:
        await console.async_order("limit_mon", WRITE_TIMER, value)
    with pytest.raises(ServiceValidationError) as err:
        await console.async_order("limit_mon", WRITE_TIMER, "99")
    assert err.value.translation_key == "orders_too_fast"
    assert _sent(mqtt_mock) == values
    assert "too fast" in caplog.text
    clock[0] += ORDER_WINDOW
    await console.async_order("limit_mon", WRITE_TIMER, "99")
    assert _sent(mqtt_mock) == [*values, "99"]


async def test_quick_toggle_allowed(hass: HomeAssistant, setup, mqtt_mock, clock) -> None:
    """Unlock then lock at once is a legitimate flow, not a loop."""
    console = setup.runtime_data
    await console.async_order("limit_mon", WRITE_TIMER, "90")
    await console.async_order("limit_mon", WRITE_TIMER, "60")
    assert _sent(mqtt_mock) == ["90", "60"]


async def test_other_keys_unaffected(hass: HomeAssistant, setup, mqtt_mock, clock) -> None:
    """The pace is per key: a key at its limit does not slow the others."""
    console = setup.runtime_data
    for i in range(ORDER_BURST):
        await console.async_order("limit_mon", WRITE_TIMER, str(30 + i))
    await console.async_order("limit_tue", WRITE_TIMER, "60")
    assert _sent(mqtt_mock, f"{BASE}/limit_tue/set") == ["60"]


async def test_refused_order_does_not_count(hass: HomeAssistant, setup, mqtt_mock, clock) -> None:
    """An order refused for its pace is not remembered."""
    console = setup.runtime_data
    for i in range(ORDER_BURST):
        await console.async_order("limit_mon", WRITE_TIMER, str(30 + i))
    for _ in range(3):
        with pytest.raises(ServiceValidationError):
            await console.async_order("limit_mon", WRITE_TIMER, "99")
    clock[0] += ORDER_WINDOW
    await console.async_order("limit_mon", WRITE_TIMER, "99")
    assert len(_sent(mqtt_mock)) == ORDER_BURST + 1
