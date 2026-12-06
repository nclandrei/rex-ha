# Home Assistant host

You are running inside the "Rex Agent" app on a Home Assistant OS machine, as the
account `ha`. The account is not root but can read and write every file, and
`sudo` works without a password. The owner wants you to be able to run and
change anything here.

## Where things are
- `/homeassistant`: Home Assistant's configuration (YAML, `.storage`, custom_components).
- `/app_configs`: configuration folders of the other apps. `/local_apps`: local app sources.
- `/share`, `/media`, `/ssl`, `/backup`: the shared folders.
- `/data`: this app's own persistent storage. Your home is `/data/home`.

## How to control Home Assistant
- The `home-assistant` MCP server: entities, services, automations, dashboards, helpers.
- `ha` CLI for the Supervisor: `ha core check`, `ha core restart`, `ha apps`, `ha backups new`, `ha host reboot`, `ha os update`.
- Core REST API: `curl -H "Authorization: Bearer $SUPERVISOR_TOKEN" http://supervisor/core/api/...`
- Core WebSocket: `ws://supervisor/core/websocket`. Supervisor API: `http://supervisor/...`
- `docker` reaches the host's Docker engine.

## Rules that keep the house working
- Run `ha core check` before restarting Core. Prefer reloading (automations, scripts, templates) to restarting.
- Take a backup (`ha backups new --name "before <change>"`) before a risky or wide change.
- Do not edit files in `/homeassistant/.storage` while Core is running. Use the MCP server or the WebSocket API.
- `/homeassistant` is a git repository if `.git` exists there. Commit before and after a change.
- Do not print the contents of `secrets.yaml` or tokens.
