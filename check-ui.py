"""Exercise the shipped ingress handler without binding a socket or running tools."""
import io
import json
import os
from pathlib import Path
import runpy
import sys
from unittest.mock import Mock, patch

root = Path('rex/rootfs/usr/local/share/rex-ha')
page = (root / 'setup.html').read_bytes()
with patch.dict(os.environ, SUPERVISOR_TOKEN='fixture'), patch.object(sys, 'argv', ['ui.py', '0']), \
     patch('http.server.ThreadingHTTPServer'), patch('builtins.open', return_value=io.BytesIO(page)):
    handler = runpy.run_path(str(root / 'ui.py'))['Handler']


def request(ip, path, expected, body=None):
    instance = object.__new__(handler)
    instance.client_address = (ip, 0)
    instance.path = path
    instance.reply = Mock()
    if body is None:
        instance.do_GET()
    else:
        instance.headers = {'Content-Length': str(len(body))}
        instance.rfile = io.BytesIO(body)
        instance.do_POST()
    code, data, *_ = instance.reply.call_args.args
    assert code == expected, (path, code)
    return data


peer = '172.30.32.2'
info = {'options': {'tailscale_hostname': 'fixture'}, 'version': 'fixture', 'protected': True}
server = {}
states = []
with patch.dict(handler.do_GET.__globals__, supervisor=Mock(return_value=info),
                rex=lambda *cmd: server if cmd == ('server', 'status') else {},
                read=lambda path: '', save_token=Mock(side_effect=AssertionError)), \
     patch('os.path.exists', return_value=False), patch('subprocess.run', side_effect=AssertionError):
    request('127.0.0.1', '/status', 403)
    request('127.0.0.1', '/token', 403, b'sk-ant-oat-fixture')
    request(peer, '/token', 400, b'invalid')
    assert request(peer, '/', 200) == page
    for state in ('starting', 'needs_login', 'needs_machine_approval', 'running', 'disabled'):
        server['tailscale'] = {'state': state, 'https': {'state': 'pending'}}
        status = json.loads(request(peer, '/status', 200))
        assert status['tailscale'] == state and not status['address'] and not status['qr']
        states.append(status)

if '--preview' in sys.argv:
    # The page polls every three seconds. Only return synthetic status, even on POST.
    assert b'<script>' in page
    print(page.decode().replace('<script>', '<script>const samples = ' + json.dumps(states) + '''; let index = 0;
    window.fetch = async path => path === 'status'
      ? Response.json(samples[index++ % samples.length]) : new Response('', {status:400});''', 1))
else:
    print('PASS ingress peer, malformed token, page, status:', *(s['tailscale'] for s in states))
