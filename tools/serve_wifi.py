"""Serve only the campus export, restricted to the selected Wi-Fi subnet."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from ipaddress import ip_interface, ip_address
from pathlib import Path
import json, subprocess, shutil, sys

root = Path(__file__).resolve().parents[1] / 'build'
device = sys.argv[1] if len(sys.argv)>1 else 'wlp2s0'
addresses = json.loads(subprocess.check_output(['ip', '-j', '-4', 'addr', 'show', 'dev', device]))
addr = next(info for link in addresses for info in link['addr_info'] if info['scope']=='global')
wifi = ip_interface(f"{addr['local']}/{addr['prefixlen']}")
if not wifi.ip.is_private or wifi.ip.is_loopback:
    sys.exit('Choose a private Wi-Fi address')
web = root/'web'
dist = root/'site-campus'/'dist'
files = {('/'+name):web/name for name in ('index.js','index.wasm','index.pck','index.png',
         'index.audio.position.worklet.js','index.audio.worklet.js','OFL.txt')}
files['/index.gate.png'] = dist/'index.gate.png'
files['/favicon.ico'] = web/'index.png'
files['/'] = files['/index.html'] = dist/'index.html'
types = {'.html':'text/html; charset=utf-8','.js':'text/javascript','.wasm':'application/wasm',
         '.pck':'application/octet-stream','.png':'image/png','.txt':'text/plain'}
for f in files.values():
    if not f.is_file() or f.is_symlink():
        sys.exit(f'Invalid export: {f}')

class Campus(BaseHTTPRequestHandler):
    def do_HEAD(self):
        if self.headers.get('Host','').split(':')[0] != str(wifi.ip):
            return self.send_error(403)
        f = files.get(self.path.partition('?')[0])
        if f is None:
            return self.send_error(404)
        self.send_response(200)
        self.send_header('Content-Type',types[f.suffix])
        self.send_header('Content-Length',str(f.stat().st_size))
        self.send_header('Cache-Control','private, max-age=3600' if f.suffix in ('.pck','.wasm') else 'no-cache')
        self.end_headers()
        return f

    def do_GET(self):
        f = self.do_HEAD()
        if f:
            try:
                with f.open('rb') as src:
                    shutil.copyfileobj(src, self.wfile)
            except (BrokenPipeError, ConnectionResetError):
                pass

class LAN(ThreadingHTTPServer):
    def verify_request(self, request, peer):
        return ip_address(peer[0]) in wifi.network

with LAN((str(wifi.ip),8098),Campus) as server:
    print(f'http://{wifi.ip}:8098/?floor=2',flush=True)
    server.serve_forever()
