# SPDX-FileCopyrightText: 2026 Maja Massarini
# SPDX-License-Identifier: AGPL-3.0-only

import copy
from typing import Any, ClassVar

import home
from home_assistant_plugin.message import Command


class SetValue(Command):
    """Set a Home Assistant number helper to the value of a sensor.

    It sends the value every time it is run, changed or not: an appliance
    shared by many performers may already hold the new value when this
    command's performer runs.

    >>> import home
    >>> import home_assistant_plugin

    >>> old_state = home.appliance.sensor.powermeter.state.State(0.0)
    >>> new_state = old_state.next(-1500.5)
    >>> cmd = home_assistant_plugin.service.input_number.command.SetValue.make(
    ...     "input_number.a_meter")
    >>> msgs = cmd.make_msgs_from(old_state, new_state)
    >>> msgs
    [Command: domain 'input_number', service 'set_value', entity_id 'input_number.a_meter']
    >>> msgs[0].message["service_data"]["value"]
    -1500.5
    >>> msgs[0].message["target"]["entity_id"]
    'input_number.a_meter'
    >>> msgs = cmd.make_msgs_from(new_state, new_state)
    >>> msgs[0].message["service_data"]["value"]
    -1500.5
    """

    Message: ClassVar[dict[str, Any]] = {
        "type": "call_service",
        "domain": "input_number",
        "service": "set_value",
        "service_data": {
            "value": 0.0,
        },
        "target": {
            "entity_id": "none",
        },
    }

    def __init__(self, message):
        super(Command, self).__init__(message)
        if message["type"] == self.Message["type"]:
            self._domain = message["domain"]
            self._service = message["service"]
            self._entity_id = message["target"]["entity_id"]
        else:
            raise AttributeError(
                "Given message ({}) is not a command message"
                'it should be of type "call_service"'.format(message)
            )

    def make_msgs_from(
        self,
        old_state: home.appliance.sensor.state.State,
        new_state: home.appliance.sensor.state.State,
    ):
        self.message["service_data"]["value"] = float(new_state.value)
        return self.execute()

    @classmethod
    def make(cls, entity_id):
        message = copy.deepcopy(cls.Message)
        message["target"]["entity_id"] = entity_id
        return cls(message)
