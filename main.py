"""PyOpenGL/GLUT application entry point."""

import time
from pathlib import Path

from OpenGL.GL import *
from OpenGL.GLU import gluPerspective
from OpenGL.GLUT import *

from camera import Camera
from config import (CAMERA_MODES, USE_CLUB_ROOM_MODEL, WINDOW_HEIGHT,
                    WINDOW_TITLE, WINDOW_WIDTH,
                    THROW_PULLBACK_PIXELS, THROW_THRUST_PIXELS,
                    THROW_AIM_PIXELS,
                    THROW_MIN_MOUSE_ACCELERATION,
                    THROW_ACCELERATION_MIN_SAMPLE_SECONDS,
                    THROW_MOUSE_STOP_SECONDS, THROW_GAMEPAD_STOP_SECONDS)
from game import BowlingGame
from gamepad import XInputGamepad
from renderer import (BULB_LIGHT_POSITIONS, GRAFFITI_LIGHT_POSITIONS,
                      draw_scene)

from model_loader import Model

ASSETS = Path(__file__).parent / "assets"

ball_model = Model(ASSETS / "bowling_ball.glb", target_size=0.44)
pin_model = Model(ASSETS / "bowling_pin.glb", target_size=0.52, anchor="bottom")
room_model = None
if USE_CLUB_ROOM_MODEL:
    try:
        room_model = Model(ASSETS / "bowling_club.glb", target_size=1.0,
                                                    use_materials=True,
                           exclude_name_tokens=("Bowling_pin",))
    except Exception as exc:
        print(f"Club room model unavailable; using procedural room: {exc}")

game = BowlingGame()
camera = Camera()
xinput = XInputGamepad()
last_time = time.perf_counter()
drag_origin = None
dragging_look = False
gesture = None
gamepad_swings = {}
gamepad_swing_cancelled = set()
pad_previous_buttons = {}
pad_menu_repeat_at = 0.0

XINPUT_DPAD_UP = XInputGamepad.BUTTON_DPAD_UP
XINPUT_DPAD_DOWN = XInputGamepad.BUTTON_DPAD_DOWN
XINPUT_DPAD_LEFT = XInputGamepad.BUTTON_DPAD_LEFT
XINPUT_DPAD_RIGHT = XInputGamepad.BUTTON_DPAD_RIGHT
XINPUT_START = XInputGamepad.BUTTON_START
XINPUT_BACK = XInputGamepad.BUTTON_BACK
XINPUT_A = XInputGamepad.BUTTON_A
XINPUT_B = XInputGamepad.BUTTON_B
XINPUT_X = XInputGamepad.BUTTON_X
XINPUT_Y = XInputGamepad.BUTTON_Y


def display():
    draw_scene(game, camera, ball_model, pin_model, room_model)


def update(_value=0):
    global last_time, gesture
    now = time.perf_counter()
    dt = min(now - last_time, 0.05)
    last_time = now
    _poll_gamepads(now, dt)
    if (gesture and gesture["stage"] == "thrust"
            and gesture["valid"] and now - gesture["last_motion"] >= THROW_MOUSE_STOP_SECONDS
            and game.phase == "aiming" and game.control_mode == "aim"):
        game.set_gesture_power(gesture["peak_acceleration"])
        game.throw()
        gesture = None
    if game.phase == "aiming" and game.control_mode == "aim":
        for pad_index, swing in tuple(gamepad_swings.items()):
            if (swing["valid"]
                    and now - swing["last_motion"] >= THROW_GAMEPAD_STOP_SECONDS):
                game.set_gesture_power(swing["peak_acceleration"])
                game.throw()
                gamepad_swings.clear()
                break
    game.update(dt)
    camera.update(game.ball, dt)
    glutPostRedisplay()
    glutTimerFunc(16, update, 0)


def special_key(key, _x, _y):
    game.note_input_device("keyboard")
    if game.phase == "menu":
        if key == GLUT_KEY_UP:
            game.move_menu_selection(-1)
        elif key == GLUT_KEY_DOWN:
            game.move_menu_selection(1)
        return
    if game.phase != "aiming" or not game.debug_controls:
        return
    # Positive aim steers toward screen-left in this camera orientation.
    if key == GLUT_KEY_LEFT:
        game.change_aim(1)
    elif key == GLUT_KEY_RIGHT:
        game.change_aim(-1)
    elif game.control_mode == "power" and key == GLUT_KEY_UP:
        game.change_power(1)
    elif game.control_mode == "power" and key == GLUT_KEY_DOWN:
        game.change_power(-1)


def keyboard(key, _x, _y):
    global gesture
    game.note_input_device("keyboard")
    key = key.decode("utf-8").lower()
    if game.phase == "how_to_play":
        if key in ("\r", "\n", " ", "\x1b"):
            game.dismiss_how_to_play()
        return
    if game.phase == "menu":
        if key in ("\r", "\n"):
            if game.menu_selection == 1:
                game.open_how_to_play()
            elif game.menu_selection == 4:
                game.toggle_debug_controls()
            elif game.menu_selection == 5:
                game.start_game(game.player_count)
                game.note_input_device("keyboard")
            else:
                game.start_game(game.menu_selection - 1)
                game.note_input_device("keyboard")
        elif key == "1":
            game.start_game(1)
            game.note_input_device("keyboard")
        elif key == "2":
            game.start_game(2)
            game.note_input_device("keyboard")
        elif key == "r":
            game.start_game(game.player_count)
            game.note_input_device("keyboard")
        elif key == "\x1b":
            return
        return
    if key == "\x1b":
        gesture = None
        gamepad_swings.clear()
        gamepad_swing_cancelled.clear()
        game.return_to_menu()
        return
    if (key == " " and game.phase == "aiming" and game.control_mode == "aim"
            and game.debug_controls):
        gesture = None
        gamepad_swings.clear()
        game.enter_power_mode()
    elif key == "z" and game.phase == "aiming" and game.control_mode == "power":
        gesture = None
        gamepad_swings.clear()
        game.return_to_aim_mode()
    elif key in ("\r", "\n") and game.phase == "aiming" and game.control_mode == "power" and game.debug_controls:
        gesture = None
        gamepad_swings.clear()
        game.throw()
    elif key == " " and game.phase == "result":
        game.next_roll()
    elif key == "c":
        camera.cycle_mode()
    elif key in ("1", "2", "3", "4"):
        camera.set_mode(CAMERA_MODES[int(key) - 1])
    elif key == "a":
        game.change_start_position(1)
    elif key == "d":
        game.change_start_position(-1)


def mouse(button, state, x, y):
    global drag_origin, dragging_look, gesture
    if button in (GLUT_LEFT_BUTTON, GLUT_RIGHT_BUTTON):
        game.note_input_device("keyboard")
    if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN and camera.mode == "follow":
        drag_origin = (x, y)
        dragging_look = True
        camera.begin_look()
    elif button == GLUT_RIGHT_BUTTON and state == GLUT_UP:
        dragging_look = False
        camera.end_look()
        drag_origin = None
    elif (button == GLUT_LEFT_BUTTON and state == GLUT_DOWN
          and game.phase == "aiming" and game.control_mode == "aim"):
        dragging_look = False
        camera.end_look()
        now = time.perf_counter()
        gesture = {"stage": "pull", "start_x": x, "start_y": y, "pull_y": y,
                   "last_y": y, "last_motion": now, "peak_acceleration": 0.0,
                   "thrust_start_x": None, "thrust_start_y": None,
                   "thrust_started": None, "base_aim": game.aim,
                   "valid": False}
    elif button == GLUT_LEFT_BUTTON and state == GLUT_UP:
        if gesture and not gesture["valid"]:
            gesture = None
            game.power = 0.0


def mouse_motion(x, y):
    global drag_origin, gesture
    if dragging_look:
        game.note_input_device("keyboard")
        dx = x - drag_origin[0]
        dy = y - drag_origin[1]
        camera.look(dx, dy)
        drag_origin = (x, y)
        return
    if (gesture is None or game.phase != "aiming"
            or game.control_mode != "aim"):
        return
    game.note_input_device("keyboard")
    now = time.perf_counter()
    if gesture["stage"] == "pull":
        gesture["pull_y"] = max(gesture["pull_y"], y)
        pulled = gesture["pull_y"] - gesture["start_y"]
        if pulled >= THROW_PULLBACK_PIXELS:
            gesture["stage"] = "thrust"
    else:
        thrust_distance = gesture["pull_y"] - y
        if thrust_distance > 0 and gesture["thrust_started"] is None:
            gesture["thrust_start_x"] = x
            gesture["thrust_start_y"] = gesture["pull_y"]
            gesture["thrust_started"] = now
        if gesture["thrust_started"] is not None:
            thrust_distance = gesture["thrust_start_y"] - y
            game.set_gesture_aim(
                gesture["base_aim"], x - gesture["thrust_start_x"])
            # Estimate acceleration from displacement across the complete
            # forward stroke. A minimum time window avoids event-rate spikes.
            duration = max(now - gesture["thrust_started"],
                           THROW_ACCELERATION_MIN_SAMPLE_SECONDS)
            acceleration = max(0.0, 2.0 * thrust_distance / (duration * duration))
            gesture["peak_acceleration"] = max(
                gesture["peak_acceleration"], acceleration)
        if (thrust_distance >= THROW_THRUST_PIXELS
                and gesture["peak_acceleration"] >= THROW_MIN_MOUSE_ACCELERATION):
            gesture["valid"] = True
        game.set_gesture_power(gesture["peak_acceleration"])
    gesture["last_y"] = y
    gesture["last_motion"] = now


def _poll_gamepads(now, dt):
    """Poll XInput, route controls, and switch the active player's HUD guide."""
    global pad_previous_buttons, pad_menu_repeat_at
    connected = xinput.poll()
    current_buttons = {pad["index"]: pad["buttons"] for pad in connected}
    for pad in connected:
        index = pad["index"]
        buttons = pad["buttons"]
        pressed = buttons & ~pad_previous_buttons.get(index, 0)
        left_x, left_y = pad["left_x"], pad["left_y"]
        right_x, right_y = pad["right_x"], pad["right_y"]
        active = (buttons != 0 or abs(left_x) > 0.05 or abs(left_y) > 0.05
                  or abs(pad["right_x"]) > 0.05 or abs(right_y) > 0.05)
        active = active or pad["left_trigger"] > 0.15 or pad["right_trigger"] > 0.15
        if active:
            game.note_input_device("gamepad")

        if game.phase == "menu":
            navigate_up = bool(pressed & XINPUT_DPAD_UP) or left_y > 0.55
            navigate_down = bool(pressed & XINPUT_DPAD_DOWN) or left_y < -0.55
            if now >= pad_menu_repeat_at and (navigate_up or navigate_down):
                game.move_menu_selection(-1 if navigate_up else 1)
                pad_menu_repeat_at = now + 0.22
            if pressed & XINPUT_A:
                if game.menu_selection == 1:
                    game.open_how_to_play()
                elif game.menu_selection == 4:
                    game.toggle_debug_controls()
                elif game.menu_selection == 5:
                    game.start_game(game.player_count)
                    game.note_input_device("gamepad")
                else:
                    game.start_game(game.menu_selection - 1)
                    game.note_input_device("gamepad")
            if pressed & XINPUT_X:
                game.start_game(game.player_count)
                game.note_input_device("gamepad")
            continue

        if game.phase == "how_to_play":
            if pressed & (XINPUT_A | XINPUT_B | XINPUT_START):
                game.dismiss_how_to_play()
            continue

        camera.look_with_stick(left_x, left_y, dt)
        if pressed & XINPUT_DPAD_LEFT:
            game.change_start_position(1)
        elif pressed & XINPUT_DPAD_RIGHT:
            game.change_start_position(-1)
        if pressed & XINPUT_DPAD_UP:
            camera.set_mode(CAMERA_MODES[(camera.mode_index - 1) % len(CAMERA_MODES)])
        elif pressed & XINPUT_DPAD_DOWN:
            camera.set_mode(CAMERA_MODES[(camera.mode_index + 1) % len(CAMERA_MODES)])
        if pressed & XINPUT_Y:
            camera.cycle_mode()
        if pressed & (XINPUT_START | XINPUT_BACK):
            game.return_to_menu()
            gamepad_swings.clear()
            gamepad_swing_cancelled.clear()
        if pressed & XINPUT_A:
            if game.phase == "result":
                game.next_roll()
                gamepad_swings.clear()
        if pressed & XINPUT_B:
            if game.phase == "aiming":
                gamepad_swings.clear()
                gamepad_swing_cancelled.add(index)
                if game.control_mode == "power":
                    game.return_to_aim_mode()

        if game.phase != "aiming" or game.control_mode != "aim":
            gamepad_swings.pop(index, None)
        elif index in gamepad_swing_cancelled:
            gamepad_swings.pop(index, None)
            if right_y > -0.35:
                gamepad_swing_cancelled.discard(index)
        else:
            updated_swing = _update_gamepad_swing(
                gamepad_swings.get(index), right_x, right_y, now, index)
            if updated_swing is None:
                gamepad_swings.pop(index, None)
            else:
                gamepad_swings[index] = updated_swing
    pad_previous_buttons = current_buttons


def _update_gamepad_swing(swing, right_x, right_y, now, pad_index):
    """Read pull, thrust, sideways aim, and force from the right stick."""
    if swing is None or swing["pad_index"] != pad_index:
        if right_y <= -0.55:
            return {"pad_index": pad_index, "stage": "pull", "lowest": right_y,
                    "thrust_started": None, "last_axis": right_y,
                    "last_x": right_x, "thrust_start_x": 0.0,
                    "base_aim": game.aim,
                    "last_motion": now, "peak_acceleration": 0.0,
                    "valid": False}
        return None

    if (abs(right_y - swing["last_axis"]) > 0.012
            or abs(right_x - swing["last_x"]) > 0.012):
        swing["last_motion"] = now
    if swing["stage"] == "pull":
        swing["lowest"] = min(swing["lowest"], right_y)
        if right_y > swing["lowest"] + 0.06:
            swing["stage"] = "thrust"
            swing["thrust_started"] = now
            swing["thrust_start_x"] = right_x
            swing["base_aim"] = game.aim
    if swing["stage"] == "thrust":
        axis_travel = max(0.0, right_y - swing["lowest"])
        game.set_gesture_aim(
            swing["base_aim"],
            (right_x - swing["thrust_start_x"]) * THROW_AIM_PIXELS)
        equivalent_pixels = axis_travel * (THROW_THRUST_PIXELS * 1.5)
        duration = max(now - swing["thrust_started"],
                       THROW_ACCELERATION_MIN_SAMPLE_SECONDS)
        acceleration = 2.0 * equivalent_pixels / (duration * duration)
        swing["peak_acceleration"] = max(swing["peak_acceleration"], acceleration)
        if (axis_travel >= 1.0 and right_y >= 0.45
                and swing["peak_acceleration"] >= THROW_MIN_MOUSE_ACCELERATION):
            swing["valid"] = True
        game.set_gesture_power(swing["peak_acceleration"])
    swing["last_axis"] = right_y
    swing["last_x"] = right_x
    return swing


def reshape(width, height):
    width = max(width, 1)
    height = max(height, 1)
    target_aspect = WINDOW_WIDTH / WINDOW_HEIGHT
    if width / height > target_aspect:
        viewport_height = height
        viewport_width = max(1, int(height * target_aspect))
        viewport_x = (width - viewport_width) // 2
        viewport_y = 0
    else:
        viewport_width = width
        viewport_height = max(1, int(width / target_aspect))
        viewport_x = 0
        viewport_y = (height - viewport_height) // 2
    glViewport(viewport_x, viewport_y, viewport_width, viewport_height)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(55.0, target_aspect, 0.1, 100.0)
    glMatrixMode(GL_MODELVIEW)


def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutCreateWindow(WINDOW_TITLE.encode("utf-8"))
    glClearColor(0.055, 0.07, 0.11, 1.0)
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_NORMALIZE)
    glEnable(GL_LIGHTING)
    light_positions = BULB_LIGHT_POSITIONS
    for index, position in enumerate(light_positions):
        light = GL_LIGHT0 + index
        glEnable(light)
        glLightfv(light, GL_POSITION, position)
        glLightfv(light, GL_DIFFUSE, (0.46, 0.43, 0.36, 1.0))
        glLightfv(light, GL_AMBIENT, (0.035, 0.035, 0.035, 1.0))
        glLightf(light, GL_CONSTANT_ATTENUATION, 0.8)
        glLightf(light, GL_LINEAR_ATTENUATION, 0.025)
    if room_model is not None:
        graffiti_light_start = GL_LIGHT0 + len(light_positions)
        for index, position in enumerate(GRAFFITI_LIGHT_POSITIONS):
            light = graffiti_light_start + index
            glEnable(light)
            glLightfv(light, GL_POSITION, position)
            glLightfv(light, GL_DIFFUSE, (0.3, 0.3, 0.3, 1.0))
            glLightfv(light, GL_AMBIENT, (0.0, 0.0, 0.0, 1.0))
            glLightfv(light, GL_SPECULAR, (0.0, 0.0, 0.0, 1.0))
            glLightf(light, GL_CONSTANT_ATTENUATION, 1.0)
            glLightf(light, GL_LINEAR_ATTENUATION, 0.02)
            glLightf(light, GL_QUADRATIC_ATTENUATION, 0.001)
            glLightf(light, GL_SPOT_CUTOFF, 78.0)
            glLightf(light, GL_SPOT_EXPONENT, 5.0)
    glEnable(GL_COLOR_MATERIAL)
    glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
    glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, (0.28, 0.28, 0.28, 1.0))
    glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, 28.0)
    if room_model is not None:
        room_model.prepare()
    glutDisplayFunc(display)
    glutReshapeFunc(reshape)
    glutSpecialFunc(special_key)
    glutKeyboardFunc(keyboard)
    glutMouseFunc(mouse)
    glutMotionFunc(mouse_motion)
    glutTimerFunc(16, update, 0)
    glutMainLoop()


if __name__ == "__main__":
    main()
