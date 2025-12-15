# Decompiled with PyLingual (https://pylingual.io)
# Internal filename: '..\\..\\..\\output\\Live\\win_64_static\\Release\\python-bundle\\MIDI Remote Scripts\\Launch_Control_XL_3\\colored_encoder.py'
# Bytecode version: 3.11a7e (3495)
# Source timestamp: 2025-08-25 23:19:45 UTC (1756163985)

from Live.Device import Device
from Live.MixerDevice import MixerDevice
from ableton.v2.control_surface import LiveObjectDecorator
from ableton.v3.control_surface.elements import EncoderElement
from ableton.v3.control_surface.midi import CC_STATUS
from .colors import Rgb

SEND_VALUE_COLORS = (Rgb.BLUE, Rgb.DARK_BLUE, Rgb.TURQUOISE, Rgb.GREEN, Rgb.YELLOW, Rgb.ORANGE, Rgb.RED)


def is_send_parameter(parameter):
    parent = getattr(parameter, 'canonical_parent', None)
    if isinstance(parent, MixerDevice):
        try:
            return any(send == parameter for send in parent.sends)
        except Exception:
            name = getattr(parameter, 'name', '')
            original_name = getattr(parameter, 'original_name', '')
            return name.startswith('Send ') or original_name.startswith('Send ')
    return False


def get_color_for_parameter(parameter):
    parent = parameter.canonical_parent
    if isinstance(parent, (Device, LiveObjectDecorator)):
        return Rgb.PURPLE
    else:
        if isinstance(parent, MixerDevice):
            return Rgb.TURQUOISE
        else:
            if 'Loop' in parameter.name:
                return Rgb.YELLOW
            else:
                if 'Vertical' in parameter.name:
                    return Rgb.TURQUOISE
                else:
                    if 'Tempo' in parameter.name:
                        return Rgb.ORANGE
                    else:
                        return Rgb.WHITE
def get_color_for_pan_value(value):
    if 'R' in value:
        return Rgb.ORANGE
    else:
        if 'L' in value:
            return Rgb.DARK_BLUE
        else:
            return Rgb.WHITE_HALF


def get_color_for_send_value(parameter):
    value_range = parameter.max - parameter.min
    if value_range <= 0:
        return SEND_VALUE_COLORS[0]
    normalized_value = max(0.0, min(1.0, (parameter.value - parameter.min) / value_range))
    color_index = min(int(normalized_value * (len(SEND_VALUE_COLORS) - 1) + 0.5), len(SEND_VALUE_COLORS) - 1)
    return SEND_VALUE_COLORS[color_index]


class ColoredEncoderElement(EncoderElement):
    pass
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self._led_color_cc = self.message_identifier() - 64
        self._is_assigned_to_pan = False
        self._is_assigned_to_send = False
    def reset(self):
        self.refresh_led_color()
    def refresh_led_color(self, turn_off_if_unmapped=False):
        self._sync_led_color(turn_off_if_unmapped)
    def _update_led_color(self):
        if self._is_assigned_to_pan:
            self._send_led_color(get_color_for_pan_value(self.parameter_value))
        else:
            if self._is_assigned_to_send:
                self._send_led_color(get_color_for_send_value(self.mapped_object))
            else:
                self._send_led_color(get_color_for_parameter(self.mapped_object))
    def _sync_led_color(self, turn_off_if_unmapped=False):
        super()._update_parameter_listeners()
        self._is_assigned_to_pan = False
        self._is_assigned_to_send = False
        if self.is_mapped_to_parameter():
            self._is_assigned_to_pan = self.mapped_object.name == 'Track Panning'
            self._is_assigned_to_send = is_send_parameter(self.mapped_object)
            self._update_led_color()
        else:
            if turn_off_if_unmapped:
                self._send_led_color(Rgb.OFF)
    def _update_parameter_listeners(self):
        self._sync_led_color()
    def _send_led_color(self, color):
        message = (CC_STATUS, self._led_color_cc, color.midi_value)
        if message!= self._last_sent_message:
            self.send_midi(message)
            self._last_sent_message = message
    def _parameter_value_changed(self):
        if self.is_mapped_to_parameter() and (self._is_assigned_to_pan or self._is_assigned_to_send):
            self._update_led_color()