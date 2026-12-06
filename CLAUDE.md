# rex-ha

A Home Assistant app (formerly "add-on") that runs a Rex server and Claude Code
on Home Assistant OS, so the owner can reach HA from Rex on iPhone and Mac and
let Claude run and change anything there. Target hardware: Home Assistant Green
(ARM64, 4 GB RAM, HAOS).

## Layout
- `rex/`: the app: `config.yaml` (manifest), `Dockerfile`, `rootfs/` (copied to `/`).
  - `rootfs/etc/cont-init.d/10-rex-ha.sh`: runs at each start: pins the machine ID, writes Claude settings, turns Protection mode off.
  - `rootfs/etc/services.d/rex/run`: the Rex server (`rex server run --tailscale`), as the `ha` account.
  - `rootfs/etc/services.d/watcher/run`: guided setup and reminders through HA notifications; installs Claude Code and ha-mcp into `/data/home`.
  - `rootfs/usr/local/share/rex-ha/ui.py` and `setup.html`: the setup page (HA ingress, sidebar entry "Rex"), run by `services.d/ui/run`. It shows each part of the setup with a mark (done, working, your turn, problem), saves the Claude token into the app options and tests it with one `claude -p` request, and shows the Tailscale sign-in link, address, QR code and the devices connected now.
  - `rootfs/usr/local/bin/as-ha`: runs a command as `ha` (uid 1000) with all capabilities ambient.
  - `rootfs/usr/local/bin/ha-pair`: pairs a device through Rex's own relays (no Tailscale).
  - `rootfs/usr/local/bin/ha-claude-token`: saves a new Claude token into the app options.
- `repository.yaml`: makes this an app repository that Home Assistant can add by URL.
- `.vm/` (git-ignored): dev VM helpers: `ssh.sh` (root shell on the HAOS host, port 22222), `deploy.sh` (copy `rex/` to the VM), `ha-ws.mjs` (HA WebSocket calls), credentials.

## Decisions (2026-12-06)
- **Account:** everything runs as `ha` (uid 1000) with every container capability ambient, plus passwordless sudo. As root, Rex does not resume programs and Claude Code refuses bypass mode. Tested: resume works as `ha`, not as root.
- **Persistence:** home is `/data/home`. `/data` is a folder on the HA disk that survives restarts, updates and reboots. Claude Code and ha-mcp install there on first start.
- **Connection:** Rex built-in Tailscale, signed in from a link in an HA notification. Rex device pairing (`ha-pair`) works on the server without any account but is undocumented and not yet tested with a real client.
- **Claude auth:** one-year token from `claude setup-token`, stored in the app option `claude_token`. The watcher reads the option live (no restart) and reminds from 30 days before the token is a year old. Claude reports no expiry date for such tokens, so the age is counted from when it was saved.
- **Tailscale identity:** Rex keeps the tsnet state in `$REX_RUNTIME_DIR/tsnet`, and `/run` is emptied at every start. `10-rex-ha.sh` symlinks that folder to `/data/rex-ha/tsnet`. Without it every restart signs the node out and leaves a stale device in the tailnet (found 2026-12-06 after the owner signed in and restarted).
- **Environment:** Rex panes are login shells that inherit the server's environment, and the container already carries `SUPERVISOR_TOKEN`, so nothing copies it around. Only the Claude token is kept in a file (`/run/rex-ha/claude-token`), so a new token reaches the next terminal without a restart. The MCP server gets the HA token through `${SUPERVISOR_TOKEN}` expansion in `~/.claude.json`.
- **Capabilities:** the `privileged` list in `config.yaml` is needed. `full_access` does not make the container privileged (checked: the capability set equals the default plus that list).
- **Setup page (2026-12-06):** the owner found setup through the Configuration tab plus notifications cumbersome, and a first notification arrived late. Setup now lives on one ingress page; notifications remain for later events. The page server binds to 172.30.32.1 on a dynamic port (`ingress_port: 0`, needed with host networking) and answers only the Supervisor (172.30.32.2).
- **Name (2026-12-06):** the owner renamed the app from "Rex and Claude Code" to "Rex Agent", with support for Codex or other agents as a possible later step. Only the display name changed. The slug stays `rex` and the repository stays `rex-ha`, because a new slug would be a different app to Home Assistant. The sidebar entry stays "Rex": Home Assistant keeps the old title of an existing entry after an update, and only turning "Show in sidebar" off and on refreshes it (tested in the VM).
- **Setup page states (2026-12-06):** Rex reports the Tailscale states `disabled`, `starting`, `needs_login`, `needs_machine_approval` and `running`, and `https.state` is `pending` until the address exists. The first page handled only three of them and showed an empty step on the Green.
- **Permissions:** `bypassPermissions` by default; Protection mode is switched off by the app itself (`full_host_access` option).

## Dev loop (tart VM `rex-ha`, HAOS 18.4 generic ARM64, 4 cores, 4 GB)
```sh
tart run rex-ha --no-graphics --disk .vm/config.img   # boot (CONFIG disk carries the dev SSH key)
.vm/deploy.sh && .vm/ssh.sh 'ha apps rebuild local_rex --force'
.vm/ssh.sh 'ha apps logs local_rex'
.vm/ssh.sh 'docker exec app_local_rex /usr/local/bin/as-ha rex server status'
```
In this HA version the web UI is on port 80, apps live in `/mnt/data/supervisor/apps/local`, and the container is named `app_local_rex`.

## Publishing
Public repository: https://github.com/nclandrei/rex-ha (added in HA under Settings > Apps > App store > Repositories). Installing from it was tested in the VM: Home Assistant lists the app and builds the image. Home Assistant offers an update when `version` in `rex/config.yaml` goes up. The first commit was uploaded through the GitHub API because git on the dev Mac was blocked by an unaccepted Xcode licence, so the local folder may not be a git clone. No licence file yet.

## Verified in the VM
App builds and installs through the Supervisor; Rex server starts; HA CLI, Core API, Docker socket, sudo and config edits work from a Rex terminal; sessions and a running Claude Code survive app restart, rebuild and host reboot; setup and token-expiry notifications appear; ha-mcp connects (77 tools). With the owner's real token: a `claude -p` request using MCP and shell, and an interactive conversation in a Rex pane that created a helper, edited `configuration.yaml`, resumed after an app restart and undid both. Tailscale: after the owner signed in, the node stayed `running` with the same name across an app restart. The owner's iPhone (Rex 1.0.1, built-in Tailscale) connected to the VM's server over the tailnet, and the owner confirmed Claude works from it.

## Not yet verified
Reaching the server from the Mac, relay pairing with a real Rex client, push to a real phone. The owner set the app up on the Green on 2026-12-06 and reported that it works. Claude Code can show one-time notices (seen: "Autocompact now defaults to 400k tokens", keyed to the account) that need one keypress.

## Client side (from the Rex docs)
- Rex on iPhone has its own built-in Tailscale (Settings > Tailscale), so no Tailscale app is needed there. `rex server tailscale pair` on the HA server prints a QR code of the address for "Pair via QR Code".
- A Mac needs the Tailscale app to reach `*.ts.net` hosts, or Rex's experimental "Connect through this server's Tailscale" (Developer Mode). Having only the Mac's Rex server on the tailnet is not enough.
- `rex hosts` says hosts are kept in the user's "home" and shared by devices that follow it.
