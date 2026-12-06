# Rex and Claude Code

Runs a Rex server and Claude Code on this Home Assistant, so you can open a
terminal on it from Rex on your iPhone or Mac and let Claude work on it.

**This app has full control of the machine.** It turns its own Protection mode
off, can reach Docker on the host, and Claude Code runs without asking for
permission. Anyone who can reach the Rex server can do anything to this Home
Assistant. Install it only if that is what you want.

## Setup
1. Start the app. It sends two notifications.
2. **Connect to Tailscale:** tap the link in the notification and sign in. Then, in the Tailscale machines page, disable key expiry for this device (the next notification links to it).
3. **Claude token:** run `claude setup-token` on your computer and paste the token into *Claude token* in the Configuration tab. No restart is needed.
4. **Connect your devices.** The "Rex is ready" notification shows the address.
   - iPhone or iPad: in Rex, sign in under Settings > Tailscale (no Tailscale app needed), then add the address, or scan the code that `rex server tailscale pair` prints in a terminal on this host.
   - Mac: the Mac must be on your tailnet (the Tailscale app), then choose *Add Remote Host...* and enter the address.

## Options
- **Claude token**: from `claude setup-token`; lasts a year. You are reminded 30 days before it ends.
- **Tailscale hostname**: the device name on your tailnet.
- **Tailscale auth key**: optional; signs in without the link.
- **Notify service**: where reminders go (for example `notify.mobile_app_iphone`). Empty sends to every phone with the Home Assistant app.
- **Full host access**: lets the app turn its own Protection mode off, for the Docker socket and hardware.

## Commands in a Rex terminal
- `claude`: Claude Code, with the Home Assistant MCP server and no permission prompts.
- `ha-claude-token`: save a new Claude token.
- `ha-pair`: pair a device through Rex's relays instead of Tailscale.
