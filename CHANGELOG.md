# Changelog

## [Unreleased]

### Changed

- Mouse throwing now starts directly from aiming without requiring Space. Forward-stroke horizontal motion steers the ball while mouse acceleration sets force.
- Added a How to Play guide that appears at launch and can be reopened from the title menu above the game modes.
- Removed keyboard Q/E aiming and moved the “Press Space for next roll” prompt to a centered bottom-of-screen message.
- Updated the XInput swing to start directly from aiming. Right-stick horizontal movement now steers during the thrust; the result prompt switches between Space and A based on the active input device.
- Kept left-stick setup aiming and D-pad ball positioning, removed the extra A-to-enter-power step, and assigned B to cancel a right-stick swing.
- Added a 0.65-second gamepad settle interval before launch; right-stick movement during the interval adjusts aim and restarts the timer. Remapped the left stick from aim to follow-camera free-look.
- Updated the normal HUD and README control guide to match the new throw flow.

## [1.0.0] - 2026-11-30

Final release following the 0.2.0 beta series.

### Gameplay and interface

- Reworked the title menu with a Debug Controls toggle. Normal play uses a compact upper-left HUD; debug mode retains the detailed HUD, FPS readout, full trajectory preview, and keyboard power adjustment.
- Added a two-stage throw flow: aim with Q/E, set lateral position with A/D, press Space to enter power mode, then hold the left mouse button to pull back and thrust forward. The throw launches after the forward gesture stops; Z returns to aiming before launch.
- Added a short trajectory preview in normal mode and retained the full lane preview in debug mode.
- Added a visible power meter in normal mode, promoted “3D Bowling” in the title screen, and set the initial power to zero. The normal HUD and power meter use separate corner panels, leaving the center of the screen open. Extended the pull/thrust distances and use acceleration across the full forward stroke to set power, reducing sensitivity to a brief mouse flick or high DPI. The meter retains the last throw's power through the roll and result, then resets for the next roll.
- Positioned the normal-mode power meter vertically along the left edge during power input and shortened title-menu instructions so they remain inside the menu card.
- Locked the render viewport to 16:9 with centered letterboxing/pillarboxing on resize, enlarged the title and choice cards proportionally, and shortened the power label to keep it inside its gauge.
- Removed the normal HUD's fixed character truncation, widened its text panel, and kept the short aiming preview visible during power input.
- Added optional Windows XInput polling for Xbox-style controllers. Stick, D-pad, and button input controls aim, ball position, the power swing, camera, and roll progression. The menu and in-game guide switch between keyboard/mouse and gamepad controls based on input, tracked per player. (Tested on Flydigi Vader V4 Pro)
- Moved match restart out of active play. Keyboard R and controller X restart only from the title menu; returning to the menu preserves the current match until a mode or restart option is selected.
- Kept the camera selection shortcuts and camera cycling available alongside the new controls.

### Release notes

- Completed single-player and local two-player modes with frame scoring, strike/spare bonuses, second-throw pin reset, Turkey notification, and perfect-game recognition.
- Completed the imported bowling-alley environment, lane guides, pin/ball motion, lighting and shadows, physical scoreboard, and four camera modes.
- Set the normal render viewport to 16:9, added keyboard/mouse and XInput control guides, and kept detailed diagnostics available through Debug Controls.
- Verified Python syntax/imports and gameplay input flows. Frame rate depends on the target PC and scene load; the in-game FPS counter is available in Debug Controls.

## [0.2.0-beta.2] - 2026-11-26

Final beta update, following 0.2.0-beta.1.

### Physics and gameplay

- Rebalanced ball-to-pin impact, pin fall threshold, and directional pin-to-pin energy transfer. Direct hits topple pins more reliably, while straight throws at default power no longer produce an automatic strike.
- Added small per-throw differences in pin balance and contact angle so repeated shots produce varied pin-fall motion and settling.
- Tightened the pin-deck bounds so pins beyond the lane edge or back of the rack count as fallen, with a tipping animation.

### Scoreboard and lighting

- Fit scoreboard headings, player labels, frame marks, cumulative scores, and totals to the available board space; shortened Turkey and perfect-game headings.
- Verified strike and spare bonuses remain pending until their required following rolls are recorded. The displayed total represents all fully resolved frames.
- Added eight grouped ceiling point lights and a full-alley orthographic shadow volume. Tables, chairs, ball holders, and other room objects cast shadows onto gameplay objects and room surfaces. A depth-biased receiver pass suppresses self-shadowing; ball and pin shadows cover the full lane.

### Verification and remaining checks

- Simulated 100 centered throws at default power with no strikes, 100 centered throws at maximum power with 50 strikes, and 100 throws at force 10 with 15 strikes. Pin animation variation remained active across repeated throws.
- Python syntax checks passed for the changed modules.
- The fixed-camera view was observed near 60 FPS; sustained performance still needs measurement on the target computer during throws and pinfall.
- Pin and ball motion remain an arcade approximation, not a full rigid-body simulation.


## [0.2.0-beta.1] - 2026-11-25

First beta build, following the 0.1.0 alpha.

### Added and changed

- Integrated `bowling_club.glb` as the playable room, aligned its lane and pin deck with the gameplay coordinates, and hid duplicate static pins.
- Added stable IDs and saved home positions for pins. After the first throw, fallen pins are swept away and only standing pins reset for the second throw. Frame transitions and tenth-frame bonus racks still use a fresh rack.
- Suspended the compact 4:3 scoreboard from the ceiling with longer supports while keeping it near the ball holder.
- Adjusted ball and pin lane bounds and narrowed the reset guide path to keep play closer to its own lane.
- Lowered camera views, stopped the follow camera before the pin deck, and kept the camera mode visible in the HUD.
- Kept the procedural room available as a fallback with `USE_CLUB_ROOM_MODEL = False`.
- Added a cached shadow-map pass using ceiling-bulb lighting, with dynamic shadows on the imported room, lane, ball, and gameplay pins.

### Known issues and beta checks

- Scoreboard text can overlap: long notifications such as the Turkey message run past the display, and frame marks and totals can collide in their cells.
- Arrow-key aiming is too sensitive. Each press changes aim by 0.04 radians (about 2.3 degrees), so one press can send a shot to the reset guide on the long lane.
- The game is too easy at full power; a straight full-power throw produces strikes too often.
- Ball and reset-guide alignment with the imported room still needs tuning. Wide shots may enter a gutter or appear to follow a neighboring lane's guide.
- The new second-throw pin reset and tighter out-of-bounds pin threshold need a full play-through to confirm pin IDs, pinfall totals, and frame transitions remain correct.
- The 60 FPS target has not been measured consistently on the intended computer and resolution.
- Ball and pin motion use simplified arcade physics rather than full rigid-body simulation.
- The eight ceiling fixture lights illuminate the room; one shared top-down shadow map covers the full alley rather than generating a separate map for every bulb. Shadow quality and frame-rate impact still need testing.
- Original GLB metallic and roughness channels are not fully supported.
- The Gobble Gobble achievement is tracked only in-game; it is not connected to an external achievement or trophy platform.

## [0.1.0-alpha] - 2026-11-24

First complete alpha build of the 3D Bowling Game prototype.

### Added

- Title menu for Single Player and Local 2 Players, with keyboard selection and quick-start keys.
- Separate ten-frame scorecards for each player. Local players alternate completed frames for 20 frame-turns.
- Open-frame, spare, and strike scoring, including strike/spare bonuses and tenth-frame fill balls.
- Turkey notification and the in-game Gobble Gobble achievement after three consecutive strikes.
- Perfect-game recognition for a 300-point game.
- Physical overhead score board with one score row in single-player mode and two rows in local multiplayer. Frame columns read left to right; both rolls and the cumulative score appear in the same frame cell.
- Fixed-step ball and pin physics, swept ball-to-pin contact, pin-to-pin motion transfer, pin settling, and configurable out-of-bounds pin limits.
- Curved ball-return guides that route wide shots around the pin deck to the reset zone.
- Follow, fixed, result, and score-board camera views. Right-click drag looks around from follow view; left-click drag controls aim and power.
- FPS and gameplay status HUD.
- Ceiling light fixtures, room lighting, floor contact-shadow approximations, lane target arrows, approach markers, neon wall trim, back-wall plaques, and a ball-return rack.
- Shared floor texture for the room and lane, GLB ball and pin models, and cached static model/HUD drawing.

### Changed

- Left/Right aiming, A/D ball placement, and menu Up/Down now follow screen directions.
- The fixed overview camera sits below the hanging score board's sightline.
- `R` resets the current game and scorecards; `Esc` returns to the title menu.

### Known limitations

- Pin and ball motion use simplified arcade physics rather than a full rigid-body simulation.
- Floor shadows are contact-shadow approximations; full shadow mapping and shadows cast onto other objects are not implemented.
- The Gobble Gobble achievement is tracked in-game and is not connected to an external trophy platform.
- The project targets 60 FPS, but performance has not been formally measured across the intended test hardware.
- Original PBR materials from the GLB assets are not implemented.

### Verification

- Python syntax compilation passed for all 8 Python modules.
- Interactive gameplay, scoring scenarios, and final visual presentation still need a full alpha play-through.








