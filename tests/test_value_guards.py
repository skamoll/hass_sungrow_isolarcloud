"""Unit tests for the total_increasing guard and error formatting."""

from __future__ import annotations

from homeassistant.components.sensor import SensorStateClass

from custom_components.hass_sungrow_isolarcloud.coordinator import _describe_error
from custom_components.hass_sungrow_isolarcloud.sensor import _MonotonicTotalMixin


class _Fake(_MonotonicTotalMixin):
    def __init__(self, state_class: SensorStateClass | None) -> None:
        self.state_class = state_class


def test_small_decrease_is_held_back() -> None:
    s = _Fake(SensorStateClass.TOTAL_INCREASING)
    assert s._guard_total(5295.4, "kWh") == 5295.4
    assert s._guard_total(5295.3, "kWh") == 5295.4
    assert s._guard_total(5295.6, "kWh") == 5295.6

    # Monthly glitch seen in the wild: 427.2 -> 411.0
    month = _Fake(SensorStateClass.TOTAL_INCREASING)
    assert month._guard_total(427.2, "kWh") == 427.2
    assert month._guard_total(411.0, "kWh") == 427.2


def test_large_drop_is_accepted_as_reset() -> None:
    s = _Fake(SensorStateClass.TOTAL_INCREASING)
    assert s._guard_total(12.3, "kWh") == 12.3
    assert s._guard_total(0.0, "kWh") == 0.0
    assert s._guard_total(0.4, "kWh") == 0.4


def test_unit_change_resets_tracking() -> None:
    s = _Fake(SensorStateClass.TOTAL_INCREASING)
    assert s._guard_total(999.0, "kWh") == 999.0
    assert s._guard_total(0.99, "MWh") == 0.99


def test_non_total_sensors_and_non_numeric_pass_through() -> None:
    m = _Fake(SensorStateClass.MEASUREMENT)
    assert m._guard_total(10.0, "kW") == 10.0
    assert m._guard_total(9.0, "kW") == 9.0
    t = _Fake(SensorStateClass.TOTAL_INCREASING)
    assert t._guard_total(None, "kWh") is None
    assert t._guard_total("n/a", None) == "n/a"


def test_describe_error_adds_cause_when_message_is_truncated() -> None:
    try:
        try:
            raise TimeoutError
        except TimeoutError as inner:
            raise RuntimeError("Network error on /v1/x: ") from inner
    except RuntimeError as err:
        text = _describe_error(err)
    assert text.startswith("RuntimeError: Network error on /v1/x:")
    assert "TimeoutError" in text


def test_describe_error_keeps_complete_message() -> None:
    assert _describe_error(ValueError("HTTP 403 on /v1/y")) == "ValueError: HTTP 403 on /v1/y"


class _Base:
    async def async_added_to_hass(self) -> None:
        return None


class _Restorable(_MonotonicTotalMixin, _Base):
    def __init__(self, state_class, last) -> None:
        self.state_class = state_class
        self._last = last

    async def async_get_last_sensor_data(self):
        return self._last


async def test_guard_survives_restart_with_restored_total() -> None:
    """Regression 2026-12-13: restart at 00:46 booked 5743.5 -> 5698.8 kWh."""
    from types import SimpleNamespace

    last = SimpleNamespace(native_value=5743.5, native_unit_of_measurement="kWh")
    s = _Restorable(SensorStateClass.TOTAL_INCREASING, last)
    await s.async_added_to_hass()
    assert s._guard_total(5698.8, "kWh") == 5743.5
    assert s._guard_total(5745.1, "kWh") == 5745.1


async def test_restore_ignores_non_numeric_and_non_total_sensors() -> None:
    from types import SimpleNamespace

    bad = _Restorable(
        SensorStateClass.TOTAL_INCREASING,
        SimpleNamespace(native_value="unknown", native_unit_of_measurement="kWh"),
    )
    await bad.async_added_to_hass()
    assert bad._last_total is None
    power = _Restorable(
        SensorStateClass.MEASUREMENT,
        SimpleNamespace(native_value=3.5, native_unit_of_measurement="kW"),
    )
    await power.async_added_to_hass()
    assert power._last_total is None
    missing = _Restorable(SensorStateClass.TOTAL_INCREASING, None)
    await missing.async_added_to_hass()
    assert missing._last_total is None
