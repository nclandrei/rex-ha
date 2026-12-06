# Rex Agent for Home Assistant

An unofficial Home Assistant app (add-on) that runs a coding agent on Home
Assistant OS and lets you reach it from [Rex](https://www.superlogical.com/rex).
Open Rex on your iPhone or Mac, connect to your Home Assistant, and tell the
agent what to change. The agent is [Claude Code](https://claude.com/claude-code)
for now. Others may follow.

This project is not affiliated with Superlogical, Anthropic or Home Assistant.

## Warning

This app gives Claude full control of the machine.

- It turns its own Protection mode off and can reach Docker on the host.
- Claude Code runs with permission prompts off.
- Anyone who can reach the Rex server controls the whole machine. By default
  that is only the Tailscale user who signed the device in.

Take a backup before you install it. Do not install it on a system you cannot
afford to break.

## Requirements

- Home Assistant OS on ARM64 or x86-64, with about 1 GB of free memory
- A Tailscale account with MagicDNS and HTTPS certificates turned on
- A Claude subscription
- The Rex app on your iPhone, iPad or Mac

## Install

1. In Home Assistant, open Settings > Apps > App store. Open the menu in the
   top right corner, choose Repositories, and add this URL:

   ```
   https://github.com/nclandrei/rex-ha
   ```

2. Install "Rex Agent" and start it. The first start builds the
   image on your machine, which takes a few minutes.

## Setup

Open **Rex** in the Home Assistant sidebar. The page lists every part
of the setup with its state (done, working, your turn, or a problem) and
updates by itself.

1. **Claude Code.** Run `claude setup-token` on your computer, paste the token
   on the page and save. The page sends one small test request and tells you
   whether Claude accepted the token.
2. **Tailscale.** Tap "Sign in to Tailscale" and sign in. The page then shows
   the address to add in Rex, as text and as a QR code.
3. **Your devices.** Add the address in Rex. The page shows which devices are
   connected.

On an iPhone or iPad, sign in under Settings > Tailscale in Rex before adding
the address. A Mac needs the Tailscale app to reach it.

The page also links to the Tailscale machines page, where you can disable key
expiry for the new device. Without that, Tailscale asks you to sign in again
after 180 days.

The Claude token lasts one year. The app reminds you in Home Assistant, and on
your phone if you use the Home Assistant app, starting 30 days before it ends.

## How Claude works on the system

Claude Code runs on the Home Assistant machine itself, inside the app. It has
four ways to act:

- The [ha-mcp](https://github.com/homeassistant-ai/ha-mcp) server, for
  entities, automations, dashboards, helpers and services.
- The `ha` command, for backups, updates, restarts and other apps.
- The configuration folder at `/homeassistant`, to edit files directly.
- A shell with `sudo` and Docker, for everything else.

Rex sessions, the Claude login and the Tailscale identity are kept in the
app's data folder. They survive restarts, updates and reboots, and a running
Claude conversation resumes where it stopped.

## Status

Tested on Home Assistant OS 18.4 (ARM64) in a virtual machine with 4 GB of
memory, and in use on a Home Assistant Green. Not yet tested on x86-64.

The options are described in [rex/DOCS.md](rex/DOCS.md). Design notes are in
[CLAUDE.md](CLAUDE.md).
