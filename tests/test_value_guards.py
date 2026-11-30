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
