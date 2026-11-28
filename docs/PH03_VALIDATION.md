# PH03 support and device validation

This patch improves Humidify+Cool reporting. It is not a claim that every PH03
firmware feature has been tested on hardware.

## Changes

- Humidifier activity comes from msta, with power/off state taking precedence.
- Auto humidity uses rect when reported. Older telemetry without rect falls back
  to humt. Manual mode uses humt. The climate fallback uses the same selection.
- Product errors reports non-OK product-errors and module-errors, including
  previously unknown codes. Attributes preserve each namespace. No fault report
  means unknown, not healthy. This does not create a Repairs notification.
- Separate diagnostic sensors expose oscs, clcr, ercd and wacd unchanged.
  A stored error code is not necessarily an active fault.
- Deep clean running uses clcr: CLAC is active, CLNO/CLCM are inactive. Unknown
  codes stay unknown. Cleaning time remaining is hidden unless CLAC is active.
  psta=CLNG alone is not enough, because it can occur during startup.
- Fan oscillation reads false while power is off, preserving Breeze handling.

Existing controls include power, speed, Auto purification, humidifier modes,
manual humidity, airflow direction, oscillation, night mode, sleep timer and
water hardness. Existing sensors include air quality, temperature, humidity,
filter life and time until cleaning. Their creation depends on discovered
capabilities. PH03 is not a formaldehyde-sensing model.

## What is needed

1. Provide Home Assistant version, integration version and installation method
   (HACS or manual). State whether the connection is local or cloud fallback.
2. Download the device's integration diagnostics. Check and remove account email,
   serial number, credentials, tokens, IP addresses and network names before sharing.
3. Enable integration debug logging, perform the checks below, then disable it.
   Share only sanitized CURRENT-STATE, STATE-CHANGE,
   ENVIRONMENTAL-CURRENT-SENSOR-DATA and CURRENT-FAULTS messages. Keep field names,
   codes, timestamps and old/new arrays intact. Never share MQTT credentials.
4. For each check, record the command, physical result, Dyson app result and
   Home Assistant result. Screenshots are optional.

## Checks on the machine

1. Turn power off and on. Verify oscillation is false while powered off.
2. Set speeds 1, 5 and 10, then Auto. Check physical airflow and app state.
3. Select 45 degrees, 90 degrees and Breeze. Switch oscillation off and on.
   Check that Breeze does not immediately revert in Home Assistant.
   The generic angle selector also offers larger angles and Custom; these are
   not established as PH03-supported and should not be treated as validated.
4. Select forward and diffused airflow. Check the physical direction.
5. Toggle night mode. Set and cancel a sleep timer.
6. Set humidity to 30, 40, 50, 60 and 70 percent, then Auto humidification.
   Record humt, rect, haut, hume, msta, fpwr and ambient humidity. An idle
   humidifier at or above its target is expected. Do not manufacture humidity
   changes merely to force a transition.
7. Verify water hardness selection against the app. Restore the original value.
8. During the next normally required deep clean, follow Dyson's physical
   preparation instructions. Capture clcr, psta and cdrr before, during and
   after the cycle. Check the countdown is absent outside the cycle.
   This patch does not send an undocumented remote deep-clean command.
9. If a natural water warning or fault occurs, capture CURRENT-FAULTS before and
   after resolving it normally. Do not induce a failure or obstruct the fan.
10. Restart Home Assistant and check initial states. Test ordinary connection
    recovery and confirm entities update without changing settings themselves.

No access to the user's Home Assistant or purifier is configured in this checkout.
Installing the patch and validating physical behavior remain separate steps.
Native Dyson app schedule synchronization and all firmware-specific codes are
not verified. Home Assistant automations can schedule the exposed controls.

## Evidence

- https://github.com/cmgrayb/hass-dyson/issues/553 (PH04 captures, not PH03 hardware)
- https://github.com/Grizzelbee/ioBroker.dysonairpurifier (clcr code mapping)
- https://www.dysoncanada.ca/content/dam/dyson/maintenance/user-guides/en_CA/airtreatment/purifier-humidifiers/ph03/369093-01.pdf
