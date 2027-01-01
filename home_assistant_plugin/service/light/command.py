# SPDX-FileCopyrightText: 2023 Maja Massarini
# SPDX-License-Identifier: AGPL-3.0-only

import home
from typing import Union, ClassVar, Any
from home_assistant_plugin.message import LightCommand as Parent


class TurnOn(Parent):
    """
    >>> import home
    >>> import home_assistant_plugin

    >>> off_state = home.appliance.light.state.off.State()
    >>> on_state = off_state.next(home.appliance.light.event.forced.Event.On)
    >>> cmd = home_assistant_plugin.service.light.command.TurnOn.make("a light")
    >>> msg = cmd.make_msgs_from(off_state, on_state)
    >>> len(msg) and msg[0].service == 'turn_on'
    True
    >>> cmd.make_msgs_from(on_state, off_state)
    []
    """

    Message: ClassVar[dict[str, Any]] = {
        "type": "call_service",
        "domain": "light",
        "service": "turn_on",
        "service_data": {},
        "target": {
            "entity_id": "none",
        },
    }

    def make_msgs_from(
        self,
        old_state: Union[
            home.appliance.attribute.mixin.IsOn,
            home.appliance.attribute.mixin.IsOff,
        ],
        new_state: Union[
            home.appliance.attribute.mixin.IsOn,
            home.appliance.attribute.mixin.IsOff,
        ],
    ):
        result = []
        if (old_state.is_on != new_state.is_on) and new_state.is_on:
            result = self.execute()
        return result


class TurnOff(Parent):
    """
    >>> import home
    >>> import home_assistant_plugin

    >>> off_state = home.appliance.light.state.off.State()
    >>> on_state = off_state.next(home.appliance.light.event.forced.Event.On)
    >>> cmd = home_assistant_plugin.service.light.command.TurnOff.make("a light")
    >>> cmd.make_msgs_from(off_state, on_state)
    []
    >>> msg = cmd.make_msgs_from(on_state, off_state)
    >>> len(msg) and msg[0].service == 'turn_off'
    True
    """

    Message: ClassVar[dict[str, Any]] = {
        "type": "call_service",
        "domain": "light",
        "service": "turn_off",
        "service_data": {},
        "target": {
            "entity_id": "none",
        },
    }

    def make_msgs_from(
        self,
        old_state: Union[
            home.appliance.attribute.mixin.IsOn,
            home.appliance.attribute.mixin.IsOff,
        ],
        new_state: Union[
            home.appliance.attribute.mixin.IsOn,
            home.appliance.attribute.mixin.IsOff,
        ],
    ):
        result = []
        if (old_state.is_on != new_state.is_on) and not new_state.is_on:
            result = self.execute()
        return result


class Brightness(Parent):
    """
    >>> import home
    >>> import home_assistant_plugin

    >>> off_state = home.appliance.light.indoor.dimmerable.state.off.State()
    >>> on_state = off_state.next(home.appliance.light.indoor.dimmerable.event.forced.Event.On)
    >>> new_brightness_state = on_state.next(home.appliance.light.event.brightness.Event(51))
    >>> cmd = home_assistant_plugin.service.light.command.Brightness.make("a light")
    >>> msg = cmd.make_msgs_from(off_state, new_brightness_state)
    >>> len(msg) and msg[0].service == 'turn_on'
    True
    >>> msg[0].message["service_data"]["brightness"] == 130
    True
    >>> cmd.make_msgs_from(on_state, off_state)
    []
    """

    Message: ClassVar[dict[str, Any]] = {
        "type": "call_service",
        "domain": "light",
        "service": "turn_on",
        "service_data": {
            "brightness": 127,  # int [1,255]
        },
        "target": {
            "entity_id": "none",
        },
    }

    def make_msgs_from(
        self,
        old_state: Union[
            home.appliance.attribute.mixin.IsOn,
            home.appliance.attribute.mixin.IsOff,
            home.appliance.attribute.mixin.Brightness,
        ],
        new_state: Union[
            home.appliance.attribute.mixin.IsOn,
            home.appliance.attribute.mixin.IsOff,
            home.appliance.attribute.mixin.Brightness,
        ],
    ):
        result = []
        if new_state.is_on:
            self.message["service_data"]["brightness"] = int(
                new_state.brightness * (255 / 100)
            )
            result = self.execute()
        return result


class BrightnessChanged(Brightness):
    """Set the brightness only when the light turns on or its brightness
    changes while it is on. Unlike ``Brightness``, a performer running again
    for an event that changes neither sends nothing.

    >>> import home
    >>> import home_assistant_plugin
    >>> light = home.appliance.light.indoor.dimmerable
    >>> off_state = light.state.off.State()
    >>> on_state = off_state.next(light.event.forced.Event.On)
    >>> on_state = on_state.next(home.appliance.light.event.brightness.Event(51))
    >>> cmd = home_assistant_plugin.service.light.command.BrightnessChanged.make(
    ...     "a light")

    It sets the brightness when the light turns on,

    >>> cmd.make_msgs_from(off_state, on_state)[0].message["service_data"]
    {'brightness': 130}

    and when the brightness changes while it is on,

    >>> dimmer = on_state.next(home.appliance.light.event.brightness.Event(20))
    >>> cmd.make_msgs_from(on_state, dimmer)[0].message["service_data"]
    {'brightness': 51}

    but not again for the same brightness, nor when it turns off.

    >>> cmd.make_msgs_from(on_state, on_state)
    []
    >>> cmd.make_msgs_from(on_state, off_state)
    []
    """

    def make_msgs_from(
        self,
        old_state: Union[
            home.appliance.attribute.mixin.IsOn,
            home.appliance.attribute.mixin.Brightness,
        ],
        new_state: Union[
            home.appliance.attribute.mixin.IsOn,
            home.appliance.attribute.mixin.Brightness,
        ],
    ):
        result = []
        if new_state.is_on and (
            not old_state.is_on or old_state.brightness != new_state.brightness
        ):
            result = super(BrightnessChanged, self).make_msgs_from(
                old_state, new_state
            )
        return result


def _color(state) -> dict[str, Any]:
    """The service data that shows the color of a light state.

    A Home Assistant light (like a Philips Hue bulb) is either in a color
    temperature mode or in a color mode, and a service call sets only one
    of them. A state without saturation is white at its color temperature,
    any other is the color of its hue and saturation.
    """
    if state.saturation == 0:
        return {"color_temp_kelvin": int(state.temperature)}
    return {"hs_color": (state.hue, state.saturation)}


class Color(Parent):
    """
    >>> import home
    >>> import home_assistant_plugin

    >>> off_state = home.appliance.light.indoor.hue.state.off.State()
    >>> on_state = off_state.next(home.appliance.light.indoor.dimmerable.event.forced.Event.On)
    >>> cmd = home_assistant_plugin.service.light.command.Color.make("a light")

    Without saturation the light is white at its color temperature

    >>> white = on_state.next(home.appliance.light.event.temperature.Event(3200))
    >>> msg = cmd.make_msgs_from(off_state, white)
    >>> msg[0].service
    'turn_on'
    >>> msg[0].message["service_data"]
    {'color_temp_kelvin': 3200}

    With a saturation it shows the color of its hue

    >>> red = white.next(home.appliance.light.event.hue.Event(0))
    >>> red = red.next(home.appliance.light.event.saturation.Event(100))
    >>> msg = cmd.make_msgs_from(white, red)
    >>> msg[0].message["service_data"]
    {'hs_color': (0, 100)}

    Nothing is sent to a light which is off

    >>> cmd.make_msgs_from(on_state, off_state)
    []
    """

    Message: ClassVar[dict[str, Any]] = {
        "type": "call_service",
        "domain": "light",
        "service": "turn_on",
        "service_data": {"color_temp_kelvin": 2500},
        "target": {
            "entity_id": "none",
        },
    }

    def make_msgs_from(
        self,
        old_state: Union[
            home.appliance.attribute.mixin.IsOn,
            home.appliance.attribute.mixin.IsOff,
            home.appliance.attribute.mixin.Hue,
            home.appliance.attribute.mixin.Saturation,
            home.appliance.attribute.mixin.Temperature,
        ],
        new_state: Union[
            home.appliance.attribute.mixin.IsOn,
            home.appliance.attribute.mixin.IsOff,
            home.appliance.attribute.mixin.Hue,
            home.appliance.attribute.mixin.Saturation,
            home.appliance.attribute.mixin.Temperature,
        ],
    ):
        result = []
        if new_state.is_on:
            self.message["service_data"] = _color(new_state)
            result = self.execute()
        return result


class ColorChanged(Color):
    """Set the color only when the light turns on or the color it shows
    changes while it is on: the color temperature of a white, the hue and
    saturation of a color. Unlike ``Color``, a performer running again for
    an event that changes neither sends nothing.

    >>> import home
    >>> import home_assistant_plugin
    >>> off_state = home.appliance.light.indoor.hue.state.off.State()
    >>> on_state = off_state.next(home.appliance.light.indoor.dimmerable.event.forced.Event.On)
    >>> white = on_state.next(home.appliance.light.event.temperature.Event(3200))
    >>> cmd = home_assistant_plugin.service.light.command.ColorChanged.make("a light")

    It sets the color when the light turns on,

    >>> cmd.make_msgs_from(off_state, white)[0].message["service_data"]
    {'color_temp_kelvin': 3200}

    and when the color it shows changes while it is on,

    >>> red = white.next(home.appliance.light.event.hue.Event(0))
    >>> red = red.next(home.appliance.light.event.saturation.Event(100))
    >>> cmd.make_msgs_from(white, red)[0].message["service_data"]
    {'hs_color': (0, 100)}

    but not for a value the light doesn't show (a white ignores the hue),
    nor again for the same color, nor when it turns off.

    >>> cmd.make_msgs_from(white, white.next(home.appliance.light.event.hue.Event(120)))
    []
    >>> cmd.make_msgs_from(red, red)
    []
    >>> cmd.make_msgs_from(red, off_state)
    []
    """

    def make_msgs_from(
        self,
        old_state: Union[
            home.appliance.attribute.mixin.IsOn,
            home.appliance.attribute.mixin.Hue,
            home.appliance.attribute.mixin.Saturation,
            home.appliance.attribute.mixin.Temperature,
        ],
        new_state: Union[
            home.appliance.attribute.mixin.IsOn,
            home.appliance.attribute.mixin.Hue,
            home.appliance.attribute.mixin.Saturation,
            home.appliance.attribute.mixin.Temperature,
        ],
    ):
        result = []
        if new_state.is_on and (
            not old_state.is_on or _color(old_state) != _color(new_state)
        ):
            result = super(ColorChanged, self).make_msgs_from(
                old_state, new_state
            )
        return result


class Effect(Parent):
    """Send a native Philips Hue effect when the appliance enters show state.

    >>> import home
    >>> import home_assistant_plugin

    >>> off_state = home.appliance.light.indoor.hue.state.off.State()
    >>> show_state = off_state.next(home.appliance.light.indoor.dimmerable.event.forced.Event.Show)
    >>> cmd = home_assistant_plugin.service.light.command.Effect.make("a light")
    >>> msg = cmd.make_msgs_from(off_state, show_state)
    >>> len(msg) and msg[0].service == 'turn_on'
    True
    >>> msg[0].message["service_data"]["effect"]
    'prism'
    >>> cmd.make_msgs_from(show_state, off_state)
    []
    >>> cmd_sparkle = home_assistant_plugin.service.light.command.Effect.make("a light", effect="sparkle")
    >>> msg = cmd_sparkle.make_msgs_from(off_state, show_state)
    >>> msg[0].message["service_data"]["effect"]
    'sparkle'
    """

    Message: ClassVar[dict[str, Any]] = {
        "type": "call_service",
        "domain": "light",
        "service": "turn_on",
        "service_data": {"effect": "prism"},
        "target": {
            "entity_id": "none",
        },
    }

    @classmethod
    def make(cls, entity_id, effect="prism"):
        cmd = super().make(entity_id)
        cmd.message["service_data"]["effect"] = effect
        return cmd

    @classmethod
    def make_from_yaml(cls, entity_id, effect="prism"):
        return cls.make(entity_id, effect)

    def make_msgs_from(
        self,
        old_state: Union[home.appliance.attribute.mixin.IsShowing,],
        new_state: Union[home.appliance.attribute.mixin.IsShowing,],
    ):
        result = []
        if new_state.is_showing:
            result = self.execute()
        return result


class EffectChanged(Effect):
    """Send the effect only when the appliance starts showing. Unlike
    ``Effect``, a performer running again while the appliance keeps
    showing sends nothing.

    >>> import home
    >>> import home_assistant_plugin

    >>> off_state = home.appliance.light.indoor.hue.state.off.State()
    >>> show_state = off_state.next(home.appliance.light.indoor.dimmerable.event.forced.Event.Show)
    >>> cmd = home_assistant_plugin.service.light.command.EffectChanged.make(
    ...     "a light", effect="sparkle")

    It sends the effect when the appliance starts showing,

    >>> cmd.make_msgs_from(off_state, show_state)[0].message["service_data"]
    {'effect': 'sparkle'}

    but not again while it keeps showing, nor when it stops.

    >>> brighter = show_state.next(home.appliance.light.event.brightness.Event(80))
    >>> cmd.make_msgs_from(show_state, brighter)
    []
    >>> cmd.make_msgs_from(show_state, off_state)
    []
    """

    def make_msgs_from(
        self,
        old_state: Union[home.appliance.attribute.mixin.IsShowing,],
        new_state: Union[home.appliance.attribute.mixin.IsShowing,],
    ):
        result = []
        if not old_state.is_showing:
            result = super(EffectChanged, self).make_msgs_from(
                old_state, new_state
            )
        return result


class EffectName(Parent):
    """Play the appliance's effect, by name, every time it runs while the
    appliance is on, as ``Brightness`` does with the brightness. So a light
    that lost power gets its effect again the next time its performer runs.

    >>> import home
    >>> import home_assistant_plugin

    >>> christmas = home.appliance.socket.presence.christmas.effect
    >>> on_state = christmas.state.on.State()
    >>> for default in on_state.DEFAULTS:
    ...     on_state = on_state.next(default)
    >>> cmd = home_assistant_plugin.service.light.command.EffectName.make("light.twinkly")
    >>> msg = cmd.make_msgs_from(on_state, on_state)
    >>> msg[0].service, msg[0].message["service_data"]["effect"]
    ('turn_on', 'clear')
    >>> foggy = on_state.next(home.event.fog.Event.On)
    >>> cmd.make_msgs_from(on_state, foggy)[0].message["service_data"]["effect"]
    'fog'
    >>> off_state = on_state.next(home.appliance.socket.event.forced.Event.Off)
    >>> cmd.make_msgs_from(on_state, off_state)
    []
    """

    Message: ClassVar[dict[str, Any]] = {
        "type": "call_service",
        "domain": "light",
        "service": "turn_on",
        "service_data": {"effect": "none"},
        "target": {
            "entity_id": "none",
        },
    }

    def make_msgs_from(
        self,
        old_state: Union[home.appliance.attribute.mixin.IsOn,],
        new_state: Union[
            home.appliance.attribute.mixin.IsOn,
            home.appliance.attribute.mixin.Effect,
        ],
    ):
        result = []
        if new_state.is_on:
            self.message["service_data"]["effect"] = new_state.effect
            result = self.execute()
        return result


class EffectNameChanged(EffectName):
    """Play the appliance's effect, by name, only when the appliance turns
    on or its effect changes while it is on. Unlike ``EffectName``, a
    performer running again for an event that changes neither (the same
    brightness every minute) sends nothing.

    >>> import home
    >>> import home_assistant_plugin

    >>> christmas = home.appliance.socket.presence.christmas.effect
    >>> on_state = christmas.state.on.State()
    >>> for default in on_state.DEFAULTS:
    ...     on_state = on_state.next(default)
    >>> off_state = on_state.next(home.appliance.socket.event.forced.Event.Off)
    >>> cmd = home_assistant_plugin.service.light.command.EffectNameChanged.make(
    ...     "light.twinkly")

    It plays the effect when the appliance turns on,

    >>> cmd.make_msgs_from(off_state, on_state)[0].message["service_data"]
    {'effect': 'clear'}

    and when the effect changes while it is on,

    >>> foggy = on_state.next(home.event.fog.Event.On)
    >>> cmd.make_msgs_from(on_state, foggy)[0].message["service_data"]
    {'effect': 'fog'}

    but not again for the same effect, nor when it turns off.

    >>> cmd.make_msgs_from(on_state, on_state)
    []
    >>> cmd.make_msgs_from(on_state, off_state)
    []
    """

    def make_msgs_from(
        self,
        old_state: Union[
            home.appliance.attribute.mixin.IsOn,
            home.appliance.attribute.mixin.Effect,
        ],
        new_state: Union[
            home.appliance.attribute.mixin.IsOn,
            home.appliance.attribute.mixin.Effect,
        ],
    ):
        result = []
        if new_state.is_on and (
            not old_state.is_on or old_state.effect != new_state.effect
        ):
            result = super(EffectNameChanged, self).make_msgs_from(
                old_state, new_state
            )
        return result
