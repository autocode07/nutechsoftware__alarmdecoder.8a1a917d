"""
Message representations received from the panel through the `AlarmDecoder`_ (AD2)
devices.

:py:class:`Message`: The standard and most common message received from a panel.

.. _AlarmDecoder: http://www.alarmdecoder.com

.. moduleauthor:: Scott Petersen <scott@nutech.com>
"""

import re

from . import BaseMessage
from ..util import InvalidMessageError
from ..panels import PANEL_TYPES, ADEMCO, DSC

class Message(BaseMessage):
    """
    Represents a message from the alarm panel.
    """
    ready = False
    """Indicates whether or not the panel is in a ready state."""
    armed_away = False
    """Indicates whether or not the panel is armed away."""
    armed_home = False
    """Indicates whether or not the panel is armed home."""
    backlight_on = False
    """Indicates whether or not the keypad backlight is on."""
    programming_mode = False
    """Indicates whether or not we're in programming mode."""
    beeps = -1
    """Number of beeps associated with a message."""
    zone_bypassed = False
    """Indicates whether or not a zone is bypassed."""
    ac_power = False
    """Indicates whether or not the panel is on AC power."""
    chime_on = False
    """Indicates whether or not the chime is enabled."""
    alarm_event_occurred = False
    """Indicates whether or not an alarm event has occurred."""
    alarm_sounding = False
    """Indicates whether or not an alarm is sounding."""
    battery_low = False
    """Indicates whether or not there is a low battery."""
    entry_delay_off = False
    """Indicates whether or not the entry delay is enabled."""
    fire_alarm = False
    """Indicates whether or not a fire alarm is sounding."""
    check_zone = False
    """Indicates whether or not there are zones that require attention."""
    perimeter_only = False
    """Indicates whether or not the perimeter is armed."""
    system_fault = -1
    """Indicates if any panel specific system fault exists."""
    panel_type = ADEMCO
    """Indicates which panel type was the source of this message."""
    numeric_code = None
    """The numeric code associated with the message."""
    text = None
    """The human-readable text to be displayed on the panel LCD."""
    cursor_location = -1
    """Current cursor location on the keypad."""
    mask = 4294967295
    """Address mask this message is intended for."""
    bitfield = None
    """The bitfield associated with this message."""
    panel_data = None
    """The panel data field associated with this message."""
    _regex = re.compile(
        '^(!KPM:){0,1}(\\[[a-fA-F0-9\\-]+\\]),([a-fA-F0-9]+),(\\[[a-fA-F0-9]+\\]),(".+")$'
        )

    def __init__(self, data=None):
        """
        Constructor

        :param data: message data to parse
        :type data: string
        """
        super(Message, self).__init__()
        if data is not None:
            self._parse_message(data)

    def _parse_message(self, data):
        """
        Parse the message from the device.

        :param data: message data
        :type data: string

        :raises: :py:class:`~alarmdecoder.util.InvalidMessageError`
        """
        match = self._regex.match(data)
        if not match:
            raise InvalidMessageError('Received invalid message: {0}'.format(data))
        
        # Extract components from regex groups
        address = match.group(2)  # [address]
        bitfield = match.group(3)  # bitfield (hex)
        panel_data = match.group(4)  # [panel_data]
        text = match.group(5)  # "text"
        
        # Store the raw values
        self.bitfield = bitfield
        self.panel_data = panel_data
        self.text = text[1:-1]  # Remove quotes
        
        # Parse bitfield to extract status flags
        try:
            bf_int = int(bitfield, 16)
            
            # Extract individual bits based on typical alarm panel message format
            self.ready = bool(bf_int & 0x01)
            self.armed_away = bool(bf_int & 0x02)
            self.armed_home = bool(bf_int & 0x04)
            self.backlight_on = bool(bf_int & 0x08)
            self.programming_mode = bool(bf_int & 0x10)
            self.zone_bypassed = bool(bf_int & 0x40)
            self.ac_power = bool(bf_int & 0x80)
            self.chime_on = bool(bf_int & 0x100)
            self.alarm_event_occurred = bool(bf_int & 0x200)
            self.alarm_sounding = bool(bf_int & 0x400)
            self.battery_low = bool(bf_int & 0x800)
            self.entry_delay_off = bool(bf_int & 0x1000)
            self.fire_alarm = bool(bf_int & 0x2000)
            self.check_zone = bool(bf_int & 0x4000)
            self.perimeter_only = bool(bf_int & 0x8000)
            
            # Extract beeps from bits 28-31
            self.beeps = (bf_int >> 28) & 0x0F
            
        except ValueError:
            raise InvalidMessageError('Invalid bitfield format: {0}'.format(bitfield))

    def parse_numeric_code(self, force_hex=False):
        """
        Parses and returns the numeric code as an integer.

        The numeric code can be either base 10 or base 16, depending on
        where the message came from.

        :param force_hex: force the numeric code to be processed as base 16.
        :type force_hex: boolean

        :raises: ValueError
        """
        if self.numeric_code is None:
            return None
            
        try:
            if force_hex:
                return int(self.numeric_code, 16)
            else:
                # Try decimal first, then hex if that fails
                try:
                    return int(self.numeric_code, 10)
                except ValueError:
                    return int(self.numeric_code, 16)
        except ValueError:
            raise ValueError('Invalid numeric code format: {0}'.format(self.numeric_code))

    def dict(self, **kwargs):
        """
        Dictionary representation.
        """
        return {
            'ready': self.ready,
            'armed_away': self.armed_away,
            'armed_home': self.armed_home,
            'backlight_on': self.backlight_on,
            'programming_mode': self.programming_mode,
            'beeps': self.beeps,
            'zone_bypassed': self.zone_bypassed,
            'ac_power': self.ac_power,
            'chime_on': self.chime_on,
            'alarm_event_occurred': self.alarm_event_occurred,
            'alarm_sounding': self.alarm_sounding,
            'battery_low': self.battery_low,
            'entry_delay_off': self.entry_delay_off,
            'fire_alarm': self.fire_alarm,
            'check_zone': self.check_zone,
            'perimeter_only': self.perimeter_only,
            'system_fault': self.system_fault,
            'panel_type': self.panel_type,
            'numeric_code': self.numeric_code,
            'text': self.text,
            'cursor_location': self.cursor_location,
            'mask': self.mask,
            'bitfield': self.bitfield,
            'panel_data': self.panel_data
        }
