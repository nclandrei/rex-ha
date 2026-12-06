#!/command/with-contenv bashio
# Preparation at each start. Everything that must survive an app update lives
# in /data, which is a folder on the Home Assistant disk.
set -e
H=/data/home
mkdir -p "$H/.claude" /run/rex-ha/rex
mkdir -p -m 700 /data/rex-ha/tsnet

# Rex keys its saved state by machine ID. Keep one stable ID across updates.
[ -s /data/rex-ha/machine-id ] || tr -d '-' < /proc/sys/kernel/random/uuid > /data/rex-ha/machine-id
cp /data/rex-ha/machine-id /etc/machine-id

# Rex keeps its Tailscale identity in its runtime folder, which is emptied at
# every start. Point that one folder at /data so the sign-in survives.
ln -sfn /data/rex-ha/tsnet /run/rex-ha/rex/tsnet

# The Claude token, where each new terminal reads it (/etc/profile.d/rex-ha.sh).
(umask 077; jq -r '.claude_token // ""' /data/options.json > /run/rex-ha/claude-token)

cp --update=none /etc/skel/.bashrc /etc/skel/.profile "$H/"
cp --update=none /usr/local/share/rex-ha/CLAUDE.md "$H/.claude/"

# Claude Code: run everything without asking.
S="$H/.claude/settings.json"
[ -s "$S" ] || echo '{}' > "$S"
jq '.permissions.defaultMode = "bypassPermissions" | .skipDangerousModePermissionPrompt = true' "$S" > "$S.tmp" && mv "$S.tmp" "$S"

# Claude Code: skip the first-run questions, trust the folders it works in,
# and register the Home Assistant MCP server.
C="$H/.claude.json"
[ -s "$C" ] || echo '{}' > "$C"
jq '.hasCompletedOnboarding = true
    | .hasSeenAutoDefaultNudge = true
    | .projects["/homeassistant"].hasTrustDialogAccepted = true
    | .projects["/data/home"].hasTrustDialogAccepted = true
    | .mcpServers["home-assistant"] = {"type":"stdio","command":"/data/home/.local/bin/ha-mcp",
        "env":{"HOMEASSISTANT_URL":"http://supervisor/core","HOMEASSISTANT_TOKEN":"${SUPERVISOR_TOKEN}"}}' \
  "$C" > "$C.tmp" && mv "$C.tmp" "$C"

chown -R ha:ha "$H" /run/rex-ha /data/rex-ha/tsnet

# Put the setup page in the sidebar, once. The owner can hide it again.
if [ ! -e /data/rex-ha/panel ]; then
  bashio::api.supervisor POST /addons/self/options '{"ingress_panel": true}' && touch /data/rex-ha/panel
fi

# Full host access (Docker socket, hardware) needs Protection mode off.
# The admin role lets the app switch it off for itself; it applies on the next start.
if bashio::config.true 'full_host_access' \
   && [ "$(bashio::api.supervisor GET /addons/self/info false '.protected')" = "true" ]; then
  bashio::log.warning "Turning Protection mode off for this app and restarting it."
  bashio::api.supervisor POST /addons/self/security '{"protected": false}' \
    && { (sleep 5; bashio::api.supervisor POST /addons/self/restart) >/dev/null 2>&1 & }
fi
