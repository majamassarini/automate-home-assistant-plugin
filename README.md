# automate-home-assistant-plugin
[![Unit Tests](https://github.com/majamassarini/automate-home-assistant-plugin/actions/workflows/build.yml/badge.svg?branch=main)](https://github.com/majamassarini/automate-home-assistant-plugin/actions/workflows/build.yml)
[![codecov](https://codecov.io/gh/majamassarini/automate-home-assistant-plugin/branch/main/graph/badge.svg)](https://codecov.io/gh/majamassarini/automate-home-assistant-plugin)

The **Home Assistant** plugin for [automate-home](https://github.com/majamassarini/automate-home):
through Home Assistant's websocket API, automate-home drives the devices
Home Assistant reaches, reads its sensors and its weather, and sets its
helpers.

## Installation

```shell
pip install automate-home-assistant-plugin
```

automate-home's brain loads it when its `configuration.ini` has a
`[home_assistant]` section.

## Example

Home Assistant reads a weather station's wind speed; automate-home decides
what the house does about it. Above 6 m/s the reading becomes the
`wind.Event.Strong` event of an anemometer, and a schedule passes it to
every [outdoor curtain](https://automate-home.readthedocs.io/en/latest/appliances.html#curtainoutdoor), which opens
to protect itself:

```yaml
- kind: appliance
  name: "anemometer"
  type: sensor.anemometer
  collection: Weather
  events: []

- kind: performer
  name: "strong wind"
  role: input
  for appliance: "anemometer"
  commands: []
  triggers:
    - !home_assistant_plugin.service.sensor.float.trigger.GreaterThan
      entity_id: "sensor.wind_speed"
      value: 6.0
      events:
        - !home.event.wind.Event.Strong

- kind: schedule
  name: "strong wind to the curtains"
  type: protocol
  for groups: ["outdoor curtain commands"]
  notify more events: []
  when triggered performers: "strong wind"
```

The curtains themselves can be on another protocol, KNX for example: they
only need to be in the `outdoor curtain commands` group.

## Commands and roles

An appliance's **main** performer runs on every change of the appliance,
so it takes commands that send only what changed. A command that sends
every time it runs belongs to an **action** performer, run by its own
trigger or schedule ([Designing performers](https://automate-home.readthedocs.io/en/latest/concepts/designing_performers.html)).

| Send only when the appliance changes (main) | Send every time they run (action) |
|---|---|
| `light.command.TurnOn`, `TurnOff` | `light.command.Brightness`, `Color`, `EffectName` (while on) |
| `light.command.BrightnessChanged`, `ColorChanged`, `EffectNameChanged` | `light.command.Effect` (while showing) |
| `light.command.EffectChanged` (when it starts showing) | `media_player.command.VolumeSet`, `ShuffleSet`, `SelectSource` |
| `media_player.command.Play`, `Pause` | `input_number.command.SetValue` |

`homectl validate` warns about a command of the second column in a main
performer (`always-send`).

## Documentation

- [Designing performers](https://automate-home.readthedocs.io/en/latest/concepts/designing_performers.html): which performer a command goes in
- [Using Home Assistant](https://automate-home.readthedocs.io/en/latest/home_assistant.html): connecting, lights,
  sensors and helpers, with examples
- [Performers](https://automate-home.readthedocs.io/en/latest/concepts/wiring.html#performers): how protocol
  triggers and commands connect devices to appliances
- [Appliance reference](https://automate-home.readthedocs.io/en/latest/appliances.html): every appliance type, its
  events and its states

## Contributing

Pull requests are welcome! Read [CONTRIBUTING.md](CONTRIBUTING.md) first: contributors accept the [Contributor License Agreement](https://github.com/majamassarini/automate-home/blob/main/CLA.md) once, by ticking a box in their first pull request.

## License

automate-home-assistant-plugin is free software, licensed under the GNU Affero General Public License v3 (`AGPL-3.0-only`, see [LICENSE](LICENSE)). If you run a modified version for other people, for example as a service, you must offer them its source code. Versions published before this change keep their earlier license (MIT).

It is also available under a **commercial license**, for those who can't meet the AGPL's terms: contact the maintainer, Maja Massarini, through a GitHub issue.

The project follows the [REUSE](https://reuse.software) specification: every Python file starts with an SPDX header with the year it was created, and `REUSE.toml` covers the files that can't carry one.
