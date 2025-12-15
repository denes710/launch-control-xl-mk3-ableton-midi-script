# Decompiled with PyLingual (https://pylingual.io)
# Internal filename: '..\\..\\..\\output\\Live\\win_64_static\\Release\\python-bundle\\MIDI Remote Scripts\\Launch_Control_XL_3\\mixer.py'
# Bytecode version: 3.11a7e (3495)
# Source timestamp: 2025-10-06 14:22:37 UTC (1759760557)

from ableton.v3.control_surface.components import MixerComponent as MixerComponentBase
from ableton.v3.control_surface.components import SendIndexControlComponent as SendIndexControlComponentBase


def _iter_led_refreshable_controls(control):
    if hasattr(control, 'refresh_led_color'):
        yield control
        return
    if isinstance(control, (list, tuple)):
        for item in control:
            yield from _iter_led_refreshable_controls(item)
        return
    try:
        iterator = iter(control)
    except TypeError:
        return
    else:
        for item in iterator:
            yield from _iter_led_refreshable_controls(item)


class SendIndexControlComponent(SendIndexControlComponentBase):
    pass
    def set_led_refresh_callback(self, callback):
        self._refresh_send_leds = callback
    def _get_send_range_string(self):
        send_index = self.send_index
        num_sends = self.num_sends
        if num_sends <= 0:
            return '-\n-\n-'
        send_names = []
        for offset in range(3):
            track_index = send_index + offset
            send_names.append(self._song.return_tracks[track_index].name if track_index < num_sends else '-')
        return '\n'.join(send_names)
    def _notify_send_range(self, _):
        self.notify(self.notifications.generic, self._get_send_range_string())
        refresh_send_leds = getattr(self, '_refresh_send_leds', None)
        if refresh_send_leds is not None:
            refresh_send_leds()
class MixerComponent(MixerComponentBase):
    pass
    def __init__(self, *a, **k):
        super().__init__(*a, send_index_control_component_type=SendIndexControlComponent, **k)
        self._register_send_led_refresh_callback()
    def _register_send_led_refresh_callback(self):
        for value in vars(self).values():
            if isinstance(value, SendIndexControlComponent):
                value.set_led_refresh_callback(self._refresh_send_control_leds)
                break
    def _refresh_send_control_leds(self):
        controls = getattr(self, 'send_controls', None)
        if controls is None:
            controls = getattr(self, '_send_controls', None)
        if controls is None:
            for name, value in vars(self).items():
                if 'send' in name and 'control' in name:
                    controls = value
                    break
        if controls is None:
            return
        for control in _iter_led_refreshable_controls(controls):
            control.refresh_led_color(turn_off_if_unmapped=True)