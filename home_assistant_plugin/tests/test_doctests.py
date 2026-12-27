# SPDX-FileCopyrightText: 2021 Maja Massarini
# SPDX-License-Identifier: AGPL-3.0-only

import unittest  # noqa
import doctest
import home_assistant_plugin


def load_tests(loader, tests, ignore):
    tests.addTests(doctest.DocTestSuite(home_assistant_plugin.message))
    tests.addTests(
        doctest.DocTestSuite(home_assistant_plugin.service.light.command)
    )
    tests.addTests(
        doctest.DocTestSuite(home_assistant_plugin.service.light.trigger)
    )
    tests.addTests(
        doctest.DocTestSuite(
            home_assistant_plugin.service.media_player.command
        )
    )
    tests.addTests(
        doctest.DocTestSuite(home_assistant_plugin.service.sensor.trigger)
    )
    tests.addTests(
        doctest.DocTestSuite(home_assistant_plugin.service.notify.command)
    )
    tests.addTests(
        doctest.DocTestSuite(
            home_assistant_plugin.service.input_number.command
        )
    )

    tests.addTests(
        doctest.DocTestSuite(home_assistant_plugin.service.weather.trigger)
    )

    return tests
