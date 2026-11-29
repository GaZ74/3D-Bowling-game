"""Small optional XInput poller for Xbox-compatible controllers on Windows."""

import ctypes
import sys


class _XInputGamepad(ctypes.Structure):
    _fields_ = [
        ("buttons", ctypes.c_ushort),
        ("left_trigger", ctypes.c_ubyte),
        ("right_trigger", ctypes.c_ubyte),
        ("thumb_lx", ctypes.c_short),
        ("thumb_ly", ctypes.c_short),
        ("thumb_rx", ctypes.c_short),
        ("thumb_ry", ctypes.c_short),
    ]


class _XInputState(ctypes.Structure):
    _fields_ = [("packet_number", ctypes.c_uint32),
                ("gamepad", _XInputGamepad)]


class XInputGamepad:
    """Read up to four XInput slots without adding a Python dependency."""

    BUTTON_DPAD_UP = 0x0001
    BUTTON_DPAD_DOWN = 0x0002
    BUTTON_DPAD_LEFT = 0x0004
    BUTTON_DPAD_RIGHT = 0x0008
    BUTTON_START = 0x0010
    BUTTON_BACK = 0x0020
    BUTTON_A = 0x1000
    BUTTON_B = 0x2000
    BUTTON_X = 0x4000
    BUTTON_Y = 0x8000
    LEFT_DEADZONE = 7849 / 32768.0
    RIGHT_DEADZONE = 8689 / 32768.0

    def __init__(self):
        self._get_state = None
        if sys.platform != "win32" or not hasattr(ctypes, "WinDLL"):
            return
        for dll_name in ("xinput1_4.dll", "xinput1_3.dll", "xinput9_1_0.dll"):
            try:
                dll = ctypes.WinDLL(dll_name)
                function = dll.XInputGetState
                function.argtypes = [ctypes.c_uint32,
                                     ctypes.POINTER(_XInputState)]
                function.restype = ctypes.c_uint32
                self._get_state = function
                break
            except (OSError, AttributeError):
                continue

    @property
    def available(self):
        return self._get_state is not None

    @staticmethod
    def _axis(value, deadzone):
        normalized = value / (32768.0 if value < 0 else 32767.0)
        magnitude = abs(normalized)
        if magnitude <= deadzone:
            return 0.0
        return (1.0 if normalized >= 0 else -1.0) * (
            (magnitude - deadzone) / (1.0 - deadzone))

    def poll(self):
        """Return connected pads as dictionaries; an unavailable DLL is a no-op."""
        if self._get_state is None:
            return []
        connected = []
        for index in range(4):
            state = _XInputState()
            if self._get_state(index, ctypes.byref(state)) != 0:
                continue
            pad = state.gamepad
            connected.append({
                "index": index,
                "buttons": int(pad.buttons),
                "left_trigger": pad.left_trigger / 255.0,
                "right_trigger": pad.right_trigger / 255.0,
                "left_x": self._axis(pad.thumb_lx, self.LEFT_DEADZONE),
                "left_y": self._axis(pad.thumb_ly, self.LEFT_DEADZONE),
                "right_x": self._axis(pad.thumb_rx, self.RIGHT_DEADZONE),
                "right_y": self._axis(pad.thumb_ry, self.RIGHT_DEADZONE),
            })
        return connected
