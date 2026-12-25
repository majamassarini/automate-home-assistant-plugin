# SPDX-FileCopyrightText: 2021 Maja Massarini
# SPDX-License-Identifier: AGPL-3.0-only

import home
from home_assistant_plugin.message import Description, Trigger
from home_assistant_plugin.service.sensor.trigger import FloatMixin
from home_assistant_plugin.service.trigger import (
    GreaterThan as GTParent,
    LesserThan as LTParent,
    InBetween as IBParent,
)


class Always(FloatMixin, Trigger, home.protocol.mean.Mixin):
    def get_value(self, description: Description) -> float:
        return float(description.state)


class GreaterThan(FloatMixin, GTParent):
    pass


class LesserThan(FloatMixin, LTParent):
    pass


class InBetween(FloatMixin, IBParent):
    pass
