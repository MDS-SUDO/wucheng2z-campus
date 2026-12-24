"""Build the stand-alone static Site from a Godot Web export, without private files."""
from pathlib import Path
import gzip, hashlib, json, shutil
from concurrent.futures import ThreadPoolExecutor

root=Path(__file__).resolve().parents[1]
web=root/'build/web'
out=root/'build/site-campus/dist'
out.mkdir(parents=True,exist_ok=True)
for name in ('OFL.txt','index.png','index.audio.position.worklet.js','index.audio.worklet.js'):
    shutil.copyfile(web/name,out/name)
shutil.copyfile(root/'docs/exterior/gate.png',out/'index.gate.png')

# Each part is below static host per-file limits, and independently decodable.
def pack(data):
    buf=gzip.compress(data,compresslevel=6,mtime=0)
    name='index.'+hashlib.sha256(buf).hexdigest()[:16]+'.bin'
    (out/name).write_bytes(buf)
    return name

chunks={}
with ThreadPoolExecutor(5) as pool:
    for file in ('index.wasm','index.pck'):
        with (web/file).open('rb') as f:
            chunks[file]=list(pool.map(pack,iter(lambda:f.read(8*1024*1024),b'')))
for obsolete in out.glob('index.*.bin'):
    if not any(obsolete.name in names for names in chunks.values()):
        obsolete.unlink()

loader="""async function loadCampusFile(file) {
    const parts = MANIFEST[file];
    if (!parts) return fetch(file);
    if (!window.DecompressionStream) throw Error('请使用较新版本的浏览器打开校园漫游');
    const requests = parts.map(async name => {
        const response = await fetch(name);
        if (!response.ok) throw Error('加载失败，请刷新重试');
        return response.body;
    });
    return new Response(new ReadableStream({
        async start(controller) {
            for (const part of await Promise.all(requests)) {
                const reader = part.pipeThrough(new DecompressionStream('gzip')).getReader();
                while (true) {
                    const {done,value} = await reader.read();
                    if (done) break;
                    controller.enqueue(value);
                }
            }
            controller.close();
        }
    }), {headers:{'Content-Type': file.endsWith('.wasm') ? 'application/wasm' : 'application/octet-stream'}});
}
""".replace('MANIFEST',json.dumps(chunks))
js=(web/'index.js').read_text()
assert js.count('return fetch(file).then')==1
js=js.replace('return fetch(file).then','return loadCampusFile(file).then')
js=js.replace('controller.close();\n\t\t\t\t});','controller.close();\n\t\t\t\t}).catch(err => controller.error(err));')
(out/'index.js').write_text(loader+js)
html=(web/'index.html').read_text().replace('lang="en"','lang="zh-CN"')
html=html.replace('<style>', '''<meta name="description" content="从南门沿林荫道走进武城二中，漫游教学楼与二楼教室。">
        <style>''').replace('</style>', '''
#status {background:linear-gradient(0deg,#071d30ef,transparent 66%),url(index.gate.png) center/cover}
#status-progress {height:6px;accent-color:#ffcd80;width:min(80%,490px)}
#status:has(#status-progress:not([style*="none"]))::before {content:"武城二中校园漫游";font:600 clamp(22px,4vw,44px) sans-serif;position:absolute;bottom:18%;letter-spacing:.1em}
#status::after {content:"正在载入校园";position:absolute;bottom:12%;font:16px sans-serif}
#status:has(#status-notice[style*="block"])::after {content:"请在系统浏览器中打开"}
</style>''').replace("const missingMsg = 'Error", "const missingMsg = '当前浏览器不支持所需的图形功能，请用系统浏览器打开。")
(out/'index.html').write_text(html)
print('Site bytes',sum(f.stat().st_size for f in out.iterdir()))
