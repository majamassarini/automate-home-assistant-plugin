# SPDX-FileCopyrightText: 2026 Maja Massarini
# SPDX-License-Identifier: AGPL-3.0-only

"""
Triggers on a weather entity's condition (its state: ``sunny``, ``fog``,
``rainy``, …).

A trigger set up in the configuration names the entity, the condition and
the events to notify; the triggers built from each message Home Assistant
sends (by ``service.sensor.trigger.Factory``, for every configured entity)
carry the entity's new condition. They trigger only when the condition
changes, not when the entity's other attributes (temperature, humidity…)
do.
"""

import copy
from typing import Any, ClassVar

from home_assistant_plugin.message import Trigger

UNKNOWN = ("unknown", "unavailable")


class Condition(Trigger):
    """
    Triggers when the weather entity's condition becomes the given one.

    >>> import home
    >>> fog = Condition.make("weather.home", "fog", [home.event.fog.Event.On])
    >>> fog.is_triggered(Condition(message("weather.home", "sunny", "fog")))
    True
    >>> fog.is_triggered(Condition(message("weather.home", "fog", "fog")))
    False
    >>> fog.is_triggered(Condition(message("weather.home", "fog", "rainy")))
    False
    >>> fog.is_triggered(Condition(message("weather.other", "sunny", "fog")))
    False
    >>> str(fog)
    'Trigger entity weather.home condition fog'
    """

    Message: ClassVar[dict[str, Any]] = {
        "type": "event",
        "event": {
            "data": {
                "entity_id": "none",
                "new_state": {
                    "entity_id": "none",
                    "state": "none",
                    "attributes": {},
                },
            },
            "event_type": "state_changed",
        },
    }

    @classmethod
    def make(cls, entity_id, condition, events):
        """
        :param entity_id: the weather entity, e.g. ``weather.home``
        :param condition: the condition, e.g. ``fog``
        :param events: the events to notify

        >>> Condition.make("weather.home", "fog", []).state
        'fog'
        """
        message = copy.deepcopy(cls.Message)
        message["event"]["data"]["entity_id"] = entity_id
        message["event"]["data"]["new_state"]["state"] = condition
        return cls(message, events)

    @classmethod
    def make_from_yaml(cls, entity_id, condition, events):
        """
        >>> Condition.make_from_yaml("weather.home", "fog", []).entity_id
        'weather.home'
        """
        return cls.make(entity_id, condition, events)

    def changed(self, another_description) -> bool:
        """
        Whether the message changed the condition, and to a known one.

        >>> trigger = Condition.make("weather.home", "fog", [])
        >>> trigger.changed(Condition(message("weather.home", "sunny", "fog")))
        True
        >>> trigger.changed(Condition(message("weather.home", "sunny", "sunny")))
        False
        >>> trigger.changed(Condition(message("weather.home", "fog", "unavailable")))
        False
        """
        return (
            self.__class__ == another_description.__class__
            and another_description.state not in UNKNOWN
            and another_description.state != another_description._old_state
        )

    def is_triggered(self, another_description):
        if super(Condition, self).is_triggered(another_description):
            return (
                self.changed(another_description)
                and another_description.state == self.state
            )
        return False

    def __str__(self, *args, **kwargs):
        return "Trigger entity {} condition {}".format(
            self.entity_id, self.state
        )


class OtherCondition(Condition):
    """
    Triggers when the weather entity's condition becomes any other than the
    given one (unknown and unavailable don't count).

    >>> import home
    >>> not_fog = OtherCondition.make("weather.home", "fog", [home.event.fog.Event.Off])
    >>> not_fog.is_triggered(OtherCondition(message("weather.home", "fog", "sunny")))
    True
    >>> not_fog.is_triggered(OtherCondition(message("weather.home", "sunny", "rainy")))
    True
    >>> not_fog.is_triggered(OtherCondition(message("weather.home", "sunny", "fog")))
    False
    >>> not_fog.is_triggered(OtherCondition(message("weather.home", "fog", "unknown")))
    False
    >>> str(not_fog)
    'Trigger entity weather.home condition other than fog'
    """

    def is_triggered(self, another_description):
        if super(Condition, self).is_triggered(another_description):
            return (
                self.changed(another_description)
                and another_description.state != self.state
            )
        return False

    def __str__(self, *args, **kwargs):
        return "Trigger entity {} condition other than {}".format(
            self.entity_id, self.state
        )


def message(entity_id, old_condition, new_condition):
    """
    A Home Assistant state_changed message of a weather entity, for the
    examples.

    >>> message("weather.home", "sunny", "fog")["event"]["data"]["new_state"]["state"]
    'fog'
    """
    return {
        "type": "event",
        "event": {
            "event_type": "state_changed",
            "data": {
                "entity_id": entity_id,
                "old_state": {
                    "entity_id": entity_id,
                    "state": old_condition,
                    "attributes": {"temperature": 3},
                },
                "new_state": {
                    "entity_id": entity_id,
                    "state": new_condition,
                    "attributes": {"temperature": 2},
                },
            },
        },
    }
