# SPDX-FileCopyrightText: 2026 Maja Massarini
# SPDX-License-Identifier: AGPL-3.0-only

import unittest

import home
from home_assistant_plugin import factory
from home_assistant_plugin.service.weather.trigger import (
    Condition,
    OtherCondition,
    message,
)


class TestWeatherThroughTheGatewayFactory(unittest.TestCase):
    """A weather message goes through the factory the gateway uses, and
    only the configured trigger it matches is triggered."""

    def setUp(self):
        self.fog = Condition.make(
            "weather.home", "fog", [home.event.fog.Event.On]
        )
        self.not_fog = OtherCondition.make(
            "weather.home", "fog", [home.event.fog.Event.Off]
        )
        self.factory = factory.trigger.Factory([self.fog, self.not_fog])

    def triggered(self, old_condition, new_condition):
        incoming = self.factory.get_triggers_from(
            message("weather.home", old_condition, new_condition)
        )
        return [
            setup
            for setup in (self.fog, self.not_fog)
            if any(setup.is_triggered(trigger) for trigger in incoming)
        ]

    def test_fog_comes(self):
        self.assertEqual(self.triggered("sunny", "fog"), [self.fog])

    def test_fog_goes(self):
        self.assertEqual(self.triggered("fog", "cloudy"), [self.not_fog])

    def test_the_weather_changes_without_fog(self):
        self.assertEqual(self.triggered("sunny", "rainy"), [self.not_fog])

    def test_only_the_temperature_changes(self):
        self.assertEqual(self.triggered("fog", "fog"), [])

    def test_the_entity_becomes_unavailable(self):
        self.assertEqual(self.triggered("fog", "unavailable"), [])

    def test_another_entity(self):
        incoming = self.factory.get_triggers_from(
            message("weather.elsewhere", "sunny", "fog")
        )
        self.assertEqual(incoming, [])

    def test_the_events_notified(self):
        self.assertEqual(self.fog.events, [home.event.fog.Event.On])
