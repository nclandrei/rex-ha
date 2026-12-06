# Rex Agent

Runs a Rex server and a coding agent (Claude Code) on this Home Assistant, so
you can open a terminal on it from Rex on your iPhone or Mac and let the agent
work on it.

**This app has full control of the machine.** It turns its own Protection mode
off, can reach Docker on the host, and Claude Code runs without asking for
permission. Anyone who can reach the Rex server can do anything to this Home
Assistant. Install it only if that is what you want.

## Setup
Start the app and open **Rex** in the sidebar. The page shows each part of the setup and whether it is done:

1. **Claude Code:** run `claude setup-token` on your computer, paste the token and save. The page tests the token with one small request to Claude.
2. **Tailscale:** tap "Sign in to Tailscale". The page then shows the address to add in Rex, and a QR code of it.
3. **Your devices:** add the address in Rex. The page shows which devices are connected.

On an iPhone or iPad, sign in under Settings > Tailscale in Rex first (no Tailscale app needed). A Mac needs the Tailscale app.

The app also sends a notification when something needs you later, such as a Claude token that is about to expire.

## Options
- **Claude token**: from `claude setup-token`; lasts a year. The Rex page saves it here. You are reminded 30 days before it ends, in Home Assistant and on every phone that has the Home Assistant app.
- **Tailscale hostname**: the device name on your tailnet.
- **Full host access**: lets the app turn its own Protection mode off, for the Docker socket and hardware.

## Commands in a Rex terminal
- `claude`: Claude Code, with the Home Assistant MCP server and no permission prompts.
- `ha-claude-token`: save a new Claude token.
- `ha-pair`: pair a device through Rex's relays instead of Tailscale.
