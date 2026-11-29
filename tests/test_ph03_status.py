"""Humidify+Cool telemetry regression cases from upstream issue 553."""

import pytest

from custom_components.hass_dyson.binary_sensor import (
    DysonDeepCleanSensor,
    DysonProductErrorsSensor,
)
from custom_components.hass_dyson.climate import DysonClimateEntity
from custom_components.hass_dyson.device import DysonDevice
from custom_components.hass_dyson.humidifier import DysonHumidifierEntity
from custom_components.hass_dyson.sensor import (
    DysonCleaningTimeRemainingSensor,
    DysonHumidifierStatusSensor,
    DysonHumiditySensor,
)


@pytest.mark.parametrize(
    ("state", "expected"),
    [
        ({"haut": "ON", "humt": "0030", "rect": "0045"}, 45),
        ({"haut": "OFF", "humt": "0050", "rect": "0035"}, 50),
        ({"haut": "ON", "humt": "0050"}, 50),
    ],
)
def test_target(pure_mock_coordinator, pure_mock_sensor_entity, state, expected):
    pure_mock_coordinator.data = {"product-state": state}
    entity = pure_mock_sensor_entity(DysonHumidifierEntity, pure_mock_coordinator)
    entity._handle_coordinator_update()
    assert entity.target_humidity == expected


@pytest.mark.parametrize("entity_class", [DysonHumidifierEntity, DysonClimateEntity])
@pytest.mark.parametrize(
    ("environmental", "expected"),
    [
        ({"hact": "0052"}, 52),
        ({"hact": "OFF"}, None),
        ({"hact": ["0052", "0053"]}, 53),
        ({"hact": "0000"}, 0),
        ({"hact": "0101"}, None),
        ({}, 45),
    ],
)
def test_current_humidity(
    pure_mock_coordinator,
    pure_mock_sensor_entity,
    entity_class,
    environmental,
    expected,
):
    pure_mock_coordinator.device_capabilities = ["Humidifier"]
    pure_mock_coordinator.data = {
        "product-state": {"fpwr": "ON", "humi": "0045"},
        "environmental-data": environmental,
    }
    entity = pure_mock_sensor_entity(entity_class, pure_mock_coordinator)
    entity._handle_coordinator_update()
    assert entity.current_humidity == expected
    sensor = pure_mock_sensor_entity(DysonHumiditySensor, pure_mock_coordinator)
    sensor._handle_coordinator_update()
    assert sensor.native_value == (expected if environmental else None)


@pytest.mark.parametrize(
    ("cycle", "expected", "minutes"),
    [
        ("CLAC", True, 60),
        ("CLNO", False, None),
        ("CLCM", False, None),
        ("UNKNOWN", None, None),
    ],
)
def test_cleaning(
    pure_mock_coordinator, pure_mock_sensor_entity, cycle, expected, minutes
):
    pure_mock_coordinator.data = {"product-state": {"clcr": cycle, "cdrr": "0060"}}
    entity = pure_mock_sensor_entity(DysonDeepCleanSensor, pure_mock_coordinator)
    assert entity.is_on is expected
    countdown = pure_mock_sensor_entity(
        DysonCleaningTimeRemainingSensor, pure_mock_coordinator
    )
    countdown._handle_coordinator_update()
    assert countdown.native_value == minutes


def test_fault_recovery(pure_mock_coordinator, pure_mock_sensor_entity):
    entity = pure_mock_sensor_entity(DysonProductErrorsSensor, pure_mock_coordinator)
    pure_mock_coordinator.device._faults_data = {}
    assert entity.is_on is None
    pure_mock_coordinator.device._faults_data = {
        "product-errors": {"prot": "FAIL", "iuw0": "FAIL"},
        "module-errors": {"prot": "OK"},
    }
    assert entity.is_on is True
    assert entity.extra_state_attributes["active_errors"] == {
        "product-errors": {"prot": "FAIL", "iuw0": "FAIL"}
    }
    pure_mock_coordinator.device._faults_data = {
        "product-errors": {"prot": "OK", "iuw0": "OK"},
        "module-errors": {},
    }
    assert entity.is_on is False


def test_raw_status(pure_mock_coordinator):
    entity = DysonHumidifierStatusSensor(
        pure_mock_coordinator, "oscs", "Oscillation activity"
    )
    pure_mock_coordinator.data = {"product-state": {"oscs": ["OFF", "IDLE"]}}
    assert entity.native_value == "IDLE"
    pure_mock_coordinator.data = {"product-state": {}}
    assert entity.native_value is None


def test_fan_off_retains_oscillation_setting(
    pure_mock_coordinator, pure_mock_sensor_entity
):
    from custom_components.hass_dyson.fan import DysonFan

    pure_mock_coordinator.data = {
        "product-state": {"fpwr": "OFF", "oson": "ON", "fnsp": "0004"}
    }
    entity = pure_mock_sensor_entity(DysonFan, pure_mock_coordinator)
    entity._oscillation_supported = True
    entity._handle_coordinator_update()
    assert entity.oscillating is False


def test_retail_model_is_shown_separately_from_mqtt_prefix(pure_mock_hass):
    device = DysonDevice(
        pure_mock_hass, "TEST-SERIAL", "test", "test", "358K", model="PH03"
    )
    assert device.device_info["model"] == "PH03"
    assert device.device_info["model_id"] == "358K"
