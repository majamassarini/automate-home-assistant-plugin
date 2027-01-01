# SPDX-FileCopyrightText: 2023 Maja Massarini
# SPDX-License-Identifier: AGPL-3.0-only

from typing import Union, ClassVar, Any

import home
from home_assistant_plugin.message import Description, Trigger
from home_assistant_plugin.service.trigger import (
    ChangedState,
    ChangedAttribute,
)


class Factory:
    def __init__(self, setup_triggers):
        self._setup_triggers = setup_triggers

    def get_triggers_from(self, message):
        triggers = list()

        for klass in (On, Off, Brightness, Color, Available):
            if klass.check(message):
                triggers.append(klass(message))

        return triggers


class On(ChangedState):
    Message: ClassVar[dict[str, Any]] = {
        "type": "event",
        "event": {
            "data": {
                "entity_id": "none",
                "new_state": {
                    "entity_id": "none",
                    "state": "on",
                    "attributes": {},
                },
            },
            "event_type": "state_changed",
        },
    }

    def check(message: Description):  # type: ignore[misc]
        try:
            state = message["event"]["data"]["new_state"]["state"]
            return state == "on"
        except (KeyError, TypeError):
            pass
        return False

    DEFAULT_EVENTS = [
        home.appliance.light.indoor.dimmerable.event.forced.Event.On
    ]


class Off(ChangedState):
    Message: ClassVar[dict[str, Any]] = {
        "type": "event",
        "event": {
            "data": {
                "entity_id": "none",
                "new_state": {
                    "entity_id": "none",
                    "state": "off",
                    "attributes": {},
                },
            },
            "event_type": "state_changed",
        },
    }

    def check(message: Description):  # type: ignore[misc]
        try:
            state = message["event"]["data"]["new_state"]["state"]
            return state == "off"
        except (KeyError, TypeError):
            pass
        return False

    DEFAULT_EVENTS = [
        home.appliance.light.indoor.dimmerable.event.forced.Event.Off
    ]


class Brightness(ChangedAttribute):
    """
    >>> import home
    >>> import home_assistant_plugin
    >>> from home_assistant_plugin.message import Description, Trigger

    >>> state = home.appliance.light.indoor.hue.state.off.State()
    >>> state = state.next(home.appliance.light.indoor.dimmerable.event.forced.Event.On)
    >>> trigger = home_assistant_plugin.service.light.trigger.Brightness.make("a light")

    >>> def report(state, brightness):
    ...     return {"entity_id": "a light", "state": state,
    ...             "attributes": {"brightness": brightness}}

    >>> def change(old, new):
    ...     return Description({"type": "event", "event": {"event_type": "state_changed",
    ...         "data": {"entity_id": "a light", "old_state": old, "new_state": new}}})

    >>> dimmed = change(report("on", 249), report("on", 127))
    >>> trigger.is_triggered(dimmed)
    True
    >>> trigger.make_new_state_from(Brightness(dimmed.message), state).brightness
    49

    Home Assistant reports no brightness while the light is off

    >>> switched_off = change(report("on", 249), report("off", None))
    >>> Brightness.check(switched_off.message)
    False
    >>> trigger.is_triggered(switched_off)
    False
    >>> factory = home_assistant_plugin.service.light.trigger.Factory(None)
    >>> [type(t).__name__ for t in factory.get_triggers_from(switched_off.message)]
    ['Off']
    """

    Message: ClassVar[dict[str, Any]] = {
        "type": "event",
        "event": {
            "data": {
                "entity_id": "none",
                "new_state": {
                    "entity_id": "none",
                    "attributes": {"brightness": "0"},
                },
            },
            "event_type": "state_changed",
        },
    }

    def check(message: Description):  # type: ignore[misc]
        try:
            attributes = message["event"]["data"]["new_state"]["attributes"]
            # Home Assistant reports None while the light is off
            return attributes.get("brightness") is not None
        except (KeyError, TypeError, AttributeError):
            pass
        return False

    def is_triggered(self, another_description):
        # A report check refuses has no value to make a new state from
        return self.__class__.check(another_description.message) and super(
            Brightness, self
        ).is_triggered(another_description)

    def make_new_state_from(
        self,
        another_description: Description,
        old_state: home.appliance.attribute.mixin.Brightness,
    ) -> home.appliance.State:
        new_state = super(Brightness, self).make_new_state_from(
            another_description, old_state
        )
        new_state.brightness = int(
            another_description.message["event"]["data"]["new_state"][
                "attributes"
            ]["brightness"]
            * (100 / 255)
        )
        return new_state


class Color(ChangedAttribute):
    """
    A Home Assistant light (like a Philips Hue bulb) is either in a color
    temperature mode or in a color mode. It reports an hs_color in both, so
    the color mode decides what the light shows: white at a color
    temperature (no saturation) or the color of its hue and saturation.

    >>> import home
    >>> import home_assistant_plugin
    >>> from home_assistant_plugin.message import Description, Trigger

    >>> state = home.appliance.light.indoor.hue.state.off.State()
    >>> state = state.next(home.appliance.light.indoor.dimmerable.event.forced.Event.On)
    >>> trigger = home_assistant_plugin.service.light.trigger.Color.make("a light")

    >>> def report(attributes):
    ...     return Color({"type": "event", "event": {"event_type": "state_changed",
    ...         "data": {"entity_id": "a light", "new_state": {"entity_id": "a light",
    ...         "state": "on", "attributes": attributes}}}})

    >>> white = report({"color_mode": "color_temp", "color_temp_kelvin": 2700,
    ...                 "hs_color": (28.0, 64.0)})
    >>> Color.check(white.message)
    True
    >>> new_state = trigger.make_new_state_from(white, state)
    >>> new_state.temperature, new_state.saturation
    (2700, 0)

    >>> red = report({"color_mode": "hs", "color_temp_kelvin": None, "hs_color": (0.0, 100.0)})
    >>> new_state = trigger.make_new_state_from(red, new_state)
    >>> new_state.hue, new_state.saturation, new_state.temperature
    (0, 100, 2700)

    >>> Color.check(report({"color_mode": "color_temp", "color_temp_kelvin": None}).message)
    False

    A change of color temperature or of hue and saturation triggers it

    >>> changed = Description({"type": "event", "event": {"event_type": "state_changed",
    ...     "data": {"entity_id": "a light",
    ...       "new_state": {"entity_id": "a light", "state": "on", "attributes":
    ...         {"color_mode": "color_temp", "color_temp_kelvin": 3000, "hs_color": (27.0, 50.0)}},
    ...       "old_state": {"entity_id": "a light", "state": "on", "attributes":
    ...         {"color_mode": "color_temp", "color_temp_kelvin": 2700, "hs_color": (28.0, 64.0)}}}}})
    >>> trigger.is_triggered(changed)
    True

    Home Assistant reports no color while the light is off

    >>> switched_off = Description({"type": "event", "event": {"event_type": "state_changed",
    ...     "data": {"entity_id": "a light",
    ...       "new_state": {"entity_id": "a light", "state": "off", "attributes":
    ...         {"color_mode": None, "color_temp_kelvin": None, "hs_color": None}},
    ...       "old_state": {"entity_id": "a light", "state": "on", "attributes":
    ...         {"color_mode": "xy", "color_temp_kelvin": None, "hs_color": (100.2, 73.7)}}}}})
    >>> trigger.is_triggered(switched_off)
    False
    """

    Message: ClassVar[dict[str, Any]] = {
        "type": "event",
        "event": {
            "data": {
                "entity_id": "none",
                "new_state": {
                    "entity_id": "none",
                    "attributes": {
                        "color_temp_kelvin": 2500,
                        "hs_color": (1, 1),
                    },
                },
            },
            "event_type": "state_changed",
        },
    }

    def check(message: Description):  # type: ignore[misc]
        try:
            attributes = message["event"]["data"]["new_state"]["attributes"]
            # Home Assistant reports None while the light is off
            if attributes.get("color_mode") == "color_temp":
                return attributes.get("color_temp_kelvin") is not None
            return attributes.get("hs_color") is not None
        except (KeyError, TypeError, AttributeError):
            pass
        return False

    def is_triggered(self, another_description):
        # A report check refuses has no value to make a new state from
        return self.__class__.check(another_description.message) and super(
            Color, self
        ).is_triggered(another_description)

    def make_new_state_from(
        self,
        another_description: Description,
        old_state: Union[
            home.appliance.attribute.mixin.Hue,
            home.appliance.attribute.mixin.Saturation,
            home.appliance.attribute.mixin.Temperature,
        ],
    ) -> home.appliance.State:
        new_state = super(Color, self).make_new_state_from(
            another_description, old_state
        )
        attributes = another_description.message["event"]["data"]["new_state"][
            "attributes"
        ]
        if attributes.get("color_mode") == "color_temp":
            new_state.temperature = attributes["color_temp_kelvin"]
            new_state.saturation = 0
        else:
            hue, saturation = attributes["hs_color"]
            new_state.hue = round(hue)
            new_state.saturation = round(saturation)
        return new_state


class Available(Trigger):
    """A light that was unavailable reports a state again: the device is up
    and listening (it was powered on, it rebooted, it reconnected). It
    notifies no event by default, so it changes nothing in the appliance:
    its performer sends what the device needs again.

    >>> import home
    >>> import home_assistant_plugin
    >>> from home_assistant_plugin.message import Description, Trigger

    >>> trigger = home_assistant_plugin.service.light.trigger.Available.make("a light")

    >>> def change(old, new):
    ...     return Description({"type": "event", "event": {"event_type": "state_changed",
    ...         "data": {"entity_id": "a light",
    ...                  "old_state": {"entity_id": "a light", "state": old},
    ...                  "new_state": {"entity_id": "a light", "state": new}}}})

    Back from unavailable, on or off:

    >>> trigger.is_triggered(change("unavailable", "on"))
    True
    >>> trigger.is_triggered(change("unavailable", "off"))
    True

    Not for a light that was already available, nor one still unknown:

    >>> trigger.is_triggered(change("off", "on"))
    False
    >>> trigger.is_triggered(change("unavailable", "unknown"))
    False

    It changes nothing in the appliance (the gateway passes the trigger it
    built from the message):

    >>> state = home.appliance.light.indoor.hue.state.off.State()
    >>> message = change("unavailable", "on")
    >>> received = Available(message.message)
    >>> trigger.make_new_state_from(received, state) == state
    True

    The factory builds it, with ``On``, from such a message:

    >>> factory = home_assistant_plugin.service.light.trigger.Factory(None)
    >>> [type(t).__name__ for t in factory.get_triggers_from(message.message)]
    ['On', 'Available']
    """

    UNAVAILABLE: ClassVar[tuple[str, ...]] = ("unavailable", "unknown")

    def check(message: Description):  # type: ignore[misc]
        try:
            data = message["event"]["data"]
            return (
                data["old_state"]["state"] == "unavailable"
                and data["new_state"]["state"] not in Available.UNAVAILABLE
            )
        except (KeyError, TypeError):
            pass
        return False

    def is_triggered(self, another_description):
        if super(Available, self).is_triggered(another_description):
            return Available.check(another_description.message)
        return False

    def __str__(self, *args, **kwargs):
        return "Triggered entity {} available again".format(self.entity_id)
