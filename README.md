# automate-home-assistant-plugin
[![Unit Tests](https://github.com/majamassarini/automate-home-assistant-plugin/actions/workflows/build.yml/badge.svg?branch=main)](https://github.com/majamassarini/automate-home-assistant-plugin/actions/workflows/build.yml)
[![codecov](https://codecov.io/gh/majamassarini/automate-home-assistant-plugin/branch/main/graph/badge.svg)](https://codecov.io/gh/majamassarini/automate-home-assistant-plugin)

The **Home Assistant** plugin for the [automate-home project](https://github.com/majamassarini/automate-home).

## Yaml examples of usage

Triggers for a *Home Assistant* **wind sensor**.
```yaml
- !Performer
  name: "wind trigger"
  for appliance: "wind"
  commands: []
  triggers:
    - !home_assistant_plugin.service.sensor.float.trigger.Always {entity_id: "sensor.velocita_del_vento"}

- !Performer
  name: "strong wind trigger"
  for appliance: "wind"
  commands: []
  triggers:
    - !home_assistant_plugin.service.sensor.float.trigger.GreaterThan
      entity_id: "sensor.velocita_del_vento"
      events:
        - !home.event.wind.Event.Strong
      value: 3.0
```

Command for notifying a message through *Home Assistant*.

```yaml
- !Performer
  name: "notify microwave can be detached"
  for appliance: "microwave"
  commands:
    - !home_assistant_plugin.service.notify.command.Detachable {message: "the microwave could be detached", title: "", target: [], data: {}}
  triggers: []
```

Command for setting a *Home Assistant* number helper (`input_number`) to the
value of a sensor, every time its performer runs.

```yaml
- !Performer
  name: "publish power meter"
  for appliance: "power meter"
  commands:
    - !home_assistant_plugin.service.input_number.command.SetValue {entity_id: "input_number.power_meter"}
  triggers:
    - !knx_plugin.trigger.dpt_value_power.Always
      addresses: [0x210F]
```

## Documentation

* [Using Home Assistant](https://automate-home.readthedocs.io/en/latest/home_assistant.html): connecting, and wiring Home Assistant's devices and sensors to automate-home's appliances
* [Performers](https://automate-home.readthedocs.io/en/latest/concepts/wiring.html#performers): how protocol triggers and commands connect devices to appliances

## Contributing

Pull requests are welcome! Read [CONTRIBUTING.md](CONTRIBUTING.md) first: contributors accept the [Contributor License Agreement](https://github.com/majamassarini/automate-home/blob/main/CLA.md) once, by ticking a box in their first pull request.

## License

automate-home-assistant-plugin is free software, licensed under the GNU Affero General Public License v3 (`AGPL-3.0-only`, see [LICENSE](LICENSE)). If you run a modified version for other people, for example as a service, you must offer them its source code. Versions published before this change keep their earlier license (MIT).

It is also available under a **commercial license**, for those who can't meet the AGPL's terms: contact the maintainer, Maja Massarini, through a GitHub issue.

The project follows the [REUSE](https://reuse.software) specification: every Python file starts with an SPDX header with the year it was created, and `REUSE.toml` covers the files that can't carry one.
