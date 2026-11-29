# Final Release TODO — Completed

All planned release tasks are complete. The following checklist records the delivered features and final checks.

## Gameplay and scoring

- [x] Implement ten-frame single-player and local two-player modes with separate scorecards.
- [x] Implement open-frame, spare, strike, cumulative scoring, tenth-frame bonus rolls, Turkey notification, and 300-point perfect-game recognition.
- [x] Reset only standing pins for a second throw; restore a full rack on a new frame.
- [x] Add ball-to-pin and pin-to-pin motion, settling, and out-of-bounds pinfall rules.
- [x] Keep wide shots within the alley flow and route them along the curved side guide to the reset zone.
- [x] Balance mouse-swing force against acceleration and display the force meter through the roll result.

## Controls and interface

- [x] Add Q/E precise aiming, A/D ball placement, the Space/Z aim and power flow, and a compact normal HUD.
- [x] Add the detailed Debug Controls display, full trajectory preview, and diagnostic FPS readout.
- [x] Keep the short trajectory guide visible during aiming and power input.
- [x] Lock the render viewport to 16:9 and fit title/gameplay UI to the logical layout.
- [x] Add follow, fixed, result, and scoreboard camera modes with direct keys and cycling.
- [x] Add Windows XInput controls and switch the guide by active player's most recent input device.
- [x] Confirm the XInput controls with a Flydigi Vader V4 Pro.
- [x] Move match restart to the title menu; R and controller X do not reset an active match.

## Environment, lighting, and release checks

- [x] Use the bowling-club GLB environment and shared floor texture for the alley and lanes.
- [x] Add room lighting and shadows for room objects, lane, ball, and pins.
- [x] Verify Python syntax, imports, menu flow, scoring/control state, and input-device switching.
- [x] Review gameplay performance with the FPS counter; observed performance is around 60 FPS and varies with hardware and scene load.
- [x] Update the release README and changelog.

## Accepted limitations

- Ball and pin movement use simplified arcade physics rather than a full rigid-body solver.
- The model loader supports base-color materials and textures but does not reproduce every advanced PBR channel.
- Actual frame rate varies by computer, graphics driver, resolution, and scene load.
