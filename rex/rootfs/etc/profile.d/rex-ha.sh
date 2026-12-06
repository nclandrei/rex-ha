# Environment for every terminal Rex opens.
export PATH="$HOME/.local/bin:$PATH"
# Read here, so a new token works in the next terminal without a restart.
[ -s /run/rex-ha/claude-token ] && export CLAUDE_CODE_OAUTH_TOKEN="$(cat /run/rex-ha/claude-token)"
# A new terminal starts in the Home Assistant config folder instead of the home folder.
case $- in *i*) [ "$PWD" = "$HOME" ] && cd /homeassistant ;; esac
