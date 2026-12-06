#!/command/with-contenv bashio
# One-time preparation at each start. Everything that must survive an app
# update lives in /data, which is a folder on the Home Assistant disk.
set -e
mkdir -p /data/home /data/rex-ha /run/rex-ha/rex

# Rex keys its saved state by machine ID. Keep one stable ID across updates.
[ -s /data/rex-ha/machine-id ] || tr -d '-' < /proc/sys/kernel/random/uuid > /data/rex-ha/machine-id
cp /data/rex-ha/machine-id /etc/machine-id

# What terminals need to talk to Home Assistant.
umask 077
{
  echo "export SUPERVISOR_TOKEN='${SUPERVISOR_TOKEN}'"
  echo "export HASSIO_TOKEN='${SUPERVISOR_TOKEN}'"
} > /run/rex-ha/env
: > /run/rex-ha/claude-token
if bashio::config.has_value 'claude_token'; then
  bashio::config 'claude_token' > /run/rex-ha/claude-token
fi
umask 022

# Home folder skeleton.
H=/data/home
mkdir -p "$H/.claude" "$H/.config/rex" "$H/.cache" "$H/.local/bin"
[ -e "$H/.bashrc" ] || cp /etc/skel/.bashrc "$H/.bashrc" 2>/dev/null || true
[ -e "$H/.profile" ] || cp /etc/skel/.profile "$H/.profile" 2>/dev/null || true
[ -e "$H/.claude/CLAUDE.md" ] || cp /usr/local/share/rex-ha/CLAUDE.md "$H/.claude/CLAUDE.md"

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
    | .mcpServers["home-assistant"] = {"type":"stdio","command":"/usr/local/bin/ha-mcp-run","args":[]}' \
  "$C" > "$C.tmp" && mv "$C.tmp" "$C"

git config --system --add safe.directory '*' 2>/dev/null || true
# Rex keeps its Tailscale identity in its runtime folder, which is emptied at
# every start. Point that one folder at /data so the sign-in survives.
mkdir -p /data/rex-ha/tsnet
chmod 700 /data/rex-ha/tsnet
ln -sfn /data/rex-ha/tsnet /run/rex-ha/rex/tsnet

chown -R ha:ha /data/home /run/rex-ha /data/rex-ha/tsnet
chmod 700 /run/rex-ha

# Full host access (Docker socket, hardware) needs Protection mode off.
# The admin role lets the app switch it off for itself; it applies on the next start.
if bashio::config.true 'full_host_access' || ! bashio::config.exists 'full_host_access'; then
  if [ "$(bashio::api.supervisor GET /addons/self/info false '.protected')" = "true" ]; then
    bashio::log.warning "Turning Protection mode off for this app and restarting it."
    bashio::api.supervisor POST /addons/self/security '{"protected": false}' || true
    (sleep 5; bashio::api.supervisor POST /addons/self/restart) >/dev/null 2>&1 &
  fi
fi
bashio::log.info "Prepared. Data lives in /data (on the Home Assistant disk)."
