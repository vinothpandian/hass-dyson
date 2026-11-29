# PH03 support and device validation

Use HACS beta `v0.39.1b1` (`c9c20a9`) as the baseline. Run the same checklist
on the beta and the candidate on a label-confirmed PH03. Count a row as passed
when its control and readback work through Home Assistant, or when its reporting
matches the machine for a read-only feature. Record any safe test that requires
a naturally occurring condition as pending until that condition occurs.

| Workflow | Pass condition |
| --- | --- |
| Power | On and off work, and oscillation is false in standby |
| Manual airflow | The fan reports each selected speed on the 1–10 scale |
| Auto purification | Auto can be set and the state reflects the remote or MyDyson |
| Airflow direction | Forward and diffused commands match the physical airflow |
| Oscillation | The documented 0°, 45°, 90° and Breeze modes work, including pause and resume |
| Night mode | The switch agrees with the physical display and remote |
| Sleep timer | Set and cancel are reflected in Home Assistant and on the device |
| Manual humidification | On, off and every supported target are reflected in the app |
| Auto humidification | Auto, effective target, and actual humidifying or idle state agree with device telemetry |
| Room humidity and temperature | Live readings agree across the app and the relevant sensors |
| Continuous monitoring | The app can switch it and reflects the device's selected state |
| Live air quality | PM2.5, PM10, VOC, and NO₂ match the reported readings |
| Air-quality history | Home Assistant shows recorded air-quality history |
| Water hardness | Each setting round-trips and the original setting is restored |
| Water warnings and faults | A naturally occurring warning or fault appears and clears after normal recovery |
| Filter maintenance | Filter life and the replacement indication agree with the device |
| Deep-clean maintenance | Due status, an active countdown, and cycle completion agree with the device |
| MyDyson schedules | An existing schedule appears in Home Assistant and verified safe edits round-trip |
| Reconnect | Readings recover after a connection loss and settings stay intact |

Count incomplete or unverified rows on both versions and report both counts.
The 10x target requires the candidate count to be at most one tenth of the beta
count. Keep cloud limitations and physical maintenance requirements in the results,
with the observed limit for each affected row.

## Baseline observations

HACS reports `v0.39.1b1` installed. Both the authenticated Dyson manifest and
[Dyson Canada's model lookup](https://www.dysoncanada.ca/en/support/journey/troubleshooting/369093-01)
identify the connected machine as PH03 White/Silver. It reports MQTT product
code `358K`. Other models can share that code, so use the retail model when
verifying PH03-specific behavior.

- Home Assistant reported fan speed 40% after setting it from 50%, then reported
  the restored 50%. Night mode, continuous monitoring, airflow direction, Auto
  purification, sleep timer set/cancel, and 45°/90°/Breeze oscillation also
  reported the expected changes in Home Assistant. The original settings were
  restored. Physical airflow and movement still need direct observation.
- The humidity sensor reported 50%. The humidifier entity reported no current
  humidity while showing a 55% Auto target. The candidate uses the room sensor
  reading in the humidifier and climate entities.
- Home Assistant had recorded indoor air-quality statistics. The connected device
  reported a disabled Dyson schedule and no active events. The beta calendar
  reads schedules from Dyson.
- The device reported a cloud connection. The local hostname lookup failed.

## Candidate observations

Home Assistant loaded HACS beta [v0.39.1b2](https://github.com/vinothpandian/hass-dyson/releases/tag/v0.39.1b2)
after a restart and the existing PH03 entities reconnected. The registry reports
retail model PH03 and MQTT code `358K` separately.

- The room sensor, humidifier, and climate entity agreed at 50% humidity.
- Manual humidification mode and target changes were reported in Home Assistant.
  The original manual target and Auto mode were restored.
- The 0° option appeared, but the stationary preset did not round-trip on this
  firmware with oscillation paused at 90°. The prior 90° setting was restored.
  The control is omitted in `v0.39.1b3` while this row remains pending. Capture
  a MyDyson or remote transition before implementing another command.
- The pre-existing HCHO entity was unavailable after the candidate loaded. PH03
  has no formaldehyde sensor. Existing entity registry records were preserved.
- No MyDyson schedule was present at baseline. The overnight calendar case has
  a regression test and still needs a real schedule for comparison. The b2
  schedule query wrongly used the retail model in place of the protocol code.
  The b3 candidate fixes that lookup.

Local tests passed on the baseline and b2. The work adds no runtime dependencies
or custom frontend code. The PH03 workflow checklist still has pending rows, so
the 10x comparison is unverified.

Home Assistant also loaded [v0.39.1b3](https://github.com/vinothpandian/hass-dyson/releases/tag/v0.39.1b3).
The exact PH03 device reported 50% in the sensor, humidifier, and climate entity.
The schedule sensor recovered to disabled with zero stored events. The failed
0° option was absent. The b3 suite passed 3,304 tests with 2 skipped, and runtime
code is 106 lines smaller than the baseline.

With b3 running, the PH03 accepted the existing fixed-angle action at `175°`
for both limits. After the command settled, the reported oscillation activity
was `OFF`. The original power, speed, and paused 90° settings were restored.
The b4 candidate uses this command for its stationary preset and keeps a paused
90° sweep distinct. Restarting oscillation from the stationary center selects 45°.

The installed [v0.39.1b4](https://github.com/vinothpandian/hass-dyson/releases/tag/v0.39.1b4)
round-tripped through Home Assistant on the exact PH03. Selecting 0° reported
both angles at 175° and activity `OFF`. The fan toggle resumed at 45° and the
device reported activity `ON`. Power, speed, mode and paused angle were restored.
No MyDyson schedules were present. Local tests reported 3,305 passed and 2 skipped.
The integration has 70 fewer runtime lines than b1.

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

The Dyson calendar shows schedules read from MyDyson. Use Home Assistant
automations to schedule the controls from Home Assistant. Editing MyDyson
schedules from Home Assistant remains unverified.

## Evidence

- https://github.com/cmgrayb/hass-dyson/issues/553 (PH04 captures, not PH03 hardware)
- https://github.com/Grizzelbee/ioBroker.dysonairpurifier (clcr code mapping)
- https://www.dysoncanada.ca/content/dam/dyson/maintenance/user-guides/en_CA/airtreatment/purifier-humidifiers/ph03/369093-01.pdf
