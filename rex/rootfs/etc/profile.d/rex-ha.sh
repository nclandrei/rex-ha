# Environment for every terminal Rex opens.
export PATH="$HOME/.local/bin:$PATH"
export REX_RUNTIME_DIR=/run/rex-ha/rex
export UV_CACHE_DIR="$HOME/.cache/uv"
[ -r /run/rex-ha/env ] && . /run/rex-ha/env
if [ -s /run/rex-ha/claude-token ]; then
  CLAUDE_CODE_OAUTH_TOKEN="$(cat /run/rex-ha/claude-token)"; export CLAUDE_CODE_OAUTH_TOKEN
fi
# A new terminal starts in the Home Assistant config folder instead of the home folder.
case $- in *i*) [ "$PWD" = "$HOME" ] && cd /homeassistant 2>/dev/null ;; esac
