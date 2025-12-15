# Decompiled with PyLingual (https://pylingual.io)
# Internal filename: '..\\..\\..\\output\\Live\\win_64_static\\Release\\python-bundle\\MIDI Remote Scripts\\Launch_Control_XL_3\\midi.py'
# Bytecode version: 3.11a7e (3495)
# Source timestamp: 2025-08-25 23:19:45 UTC (1756163985)

from ableton.v3.control_surface.midi import SYSEX_END, SYSEX_START
SYSEX_HEADER = (SYSEX_START, 0, 32, 41, 2, 21)
SET_RELATIVE_ENCODER_MODES = ((182, 69, 127), (182, 72, 127), (182, 73, 127))
def make_connection_message(connect=True):
    return SYSEX_HEADER + (2, 127 if connect else 0, SYSEX_END)
def make_enable_touch_output_message():
    return (182, 71, 127)