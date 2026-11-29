# 3D Bowling Game

A Python/PyOpenGL ten-pin bowling game, release 1.0.0. It includes separate GLB ball and pin models, a trajectory preview, mouse-gesture throwing, ten-frame scoring with strike/spare bonuses and tenth-frame fill balls, four camera modes, Windows XInput support, a shader that uses the room floor texture on the lane, and curved side guides into a reset area.

The project uses `assets/bowling_club.glb` for the alley, lanes, approach, ball returns, displays, and room decoration. Its orientation and original scale are mapped to the gameplay coordinates; the static pin meshes are replaced by the physics-driven pin rack at the same position. The procedural room remains available by setting `USE_CLUB_ROOM_MODEL = False` in `config.py`. The GLB loader preserves base-color materials and embedded textures. A title menu lets players choose single-player or local two-player mode. The live pinfall score board is fitted onto the model’s center monitor, with one row in single-player mode and two rows in local mode. In local mode, P1 and P2 alternate completed frames for 20 frame-turns. Three consecutive strikes unlock the in-game Gobble Gobble achievement, and a 300 game is recognized as a perfect game. The HUD also shows the current turn, score, controls, and camera information.

## Run on Windows

Install Python 3.10 or newer and a GLUT/FreeGLUT runtime. FreeGLUT is a native Windows dependency and is not installed by pip; its DLL must be available on `PATH`.

The game renders at a fixed 16:9 aspect ratio (1280×720 by default). Resizing to a different window shape adds black letterbox or pillarbox bars so the scene and UI keep their proportions.

From this project folder, run `setup_venv.bat` or `setup_venv.ps1`. Then launch with:

```powershell
.\.venv\Scripts\python.exe .\main.py
```

To install manually instead:

```powershell
py -m venv .venv
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -r .\requirements.txt
& .\.venv\Scripts\python.exe .\main.py
```

## Controls

- Title menu: Up/Down to select, Enter to start or toggle Debug Controls; `1` and `2` quick-start a game mode. Choose **Restart Current Game** or press `R` on the title menu to begin a fresh match in the current mode. `R` does nothing during play.
- Normal aiming: Q/E aim in 0.1-degree steps; A/D move the ball sideways; Space enters power mode. The compact HUD stays at the upper-left; a vertical power meter appears on the left during power mode.
- Normal throw: hold the left mouse button, pull the mouse back at least 120 pixels, thrust it forward at least 150 pixels, then pause to throw. Force is based on the acceleration of the full forward stroke (cursor pixels per second squared), not DPI or one short mouse event. Power starts at zero and builds gradually; the vertical meter stays visible during the roll and result so you can see the force used, then resets for the next roll. Press Z before the throw to return to aiming.
- Debug Controls (toggle in the title menu): full-length trajectory preview, FPS and verbose HUD, and Up/Down keyboard power adjustment. Enter throws using the selected debug power while in power mode.
- Xbox-style XInput controller (Windows): D-pad or left stick selects in the title menu; A confirms and X restarts the current mode from the menu. In play, left stick aims, D-pad left/right moves the ball left/right, A enters power mode or continues, and B returns to aiming. Pull the right stick down, thrust it up, and pause to throw. Y cycles cameras; Start/Back opens the title menu without resetting the match. The HUD guide switches to the active player's most recently used device; keyboard and mouse input switches it back. Controller support was confirmed with a Flydigi Vader V4 Pro. XInput uses Windows system libraries; no additional pip package is required.
- Right-click and drag: look around from the follow camera; release to recenter.
- Space: enter power mode while aiming, or continue after the pins settle.
- C: cycle follow, fixed, result, and scoreboard camera modes.
- 1-4 during play: select follow, fixed, result, or scoreboard camera directly.
- Esc: open the title menu without resetting the match. Choose a mode or **Restart Current Game** to begin another match.

The normal HUD stays in the upper-left corner and shortens the trajectory preview to about 22% of the lane. The preview remains visible while setting power. Debug Controls restores the full preview and detailed HUD.

## Physics and performance

Ball and pin motion use fixed 1/120-second physics steps. Swept ball-to-pin checks reduce tunneling, pin contacts transfer motion, and damping makes pins settle. Pins that leave the configured lane bounds or cross the far reset line are counted as fallen. Adjust `PIN_FALL_X_LIMIT`, `PIN_FALL_MIN_Z`, and `PIN_FALL_MAX_Z` in `config.py` to tune those limits. A wide shot that crosses a lane boundary follows the curved outside guide around the pin deck to the reset zone. The lane and surrounding floor sample the same `assets/floor.jpg` texture.

Static GLB geometry is compiled into OpenGL display lists and reused. HUD text is also cached between changes. Debug Controls displays measured render FPS. Performance varies with the test computer, display resolution, and scene load; 60 FPS is the target.

The physics are an arcade approximation, not a full rigid-body simulation. Eight grouped ceiling point lights illuminate the alley. A two-pass, top-down orthographic shadow map spans the full lane. The room mesh lets furniture, ball holders, and other static objects shadow gameplay objects and room surfaces; the ball and pins also cast onto the lane and room. A depth-biased receiver pass suppresses self-shadowing from the combined room mesh. Contact shadows remain as a soft fill at the ball and pins. Room rendering supports base-color textures and factors, but does not reproduce advanced PBR channels.

