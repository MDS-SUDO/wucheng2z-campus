#!/usr/bin/env node
// Node 20+, Chrome. Usage: node tools/check_web.js [output dir] [width] [height] [--gl] [--headed] [--corner] [--nine] [--fourteen]
// On Linux with DISPLAY and OpenGL, --gl also enables hardware WebGL in headless mode.
// A fresh profile, a private CDP pipe, and an ephemeral localhost server per run.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const {spawn} = require('node:child_process');
const {once} = require('node:events');
const {createServer} = require('node:http');
const {setTimeout: delay} = require('node:timers/promises');

const hosted = process.argv.includes('--site');
const mobile = process.argv.includes('--mobile');
const root = path.resolve(__dirname, '..', hosted ? 'build/site-campus/dist' : 'build/web');
const positional = process.argv.slice(2).filter(a => !a.startsWith('--'));
const out = path.resolve(positional[0] || 'build/screenshots/web');
const width = Number(positional[1] || 1920);
const height = Number(positional[2] || 1080);
const mime = {'.html': 'text/html', '.js': 'text/javascript', '.wasm': 'application/wasm',
              '.png': 'image/png', '.pck': 'application/octet-stream'};
const server = createServer((req, res) => {
    const name = new URL(req.url, 'http://localhost').pathname.slice(1) || 'index.html';
    if (name === 'favicon.ico') return res.writeHead(204).end();
    const file = path.join(root, name);
    if (!/^index[.][a-z0-9._-]+$/i.test(name) || !fs.existsSync(file))
        return res.writeHead(404).end();
    res.writeHead(200, {'Content-Type': mime[path.extname(name)] || mime['.pck'],
                        'Content-Length': fs.statSync(file).size});
    fs.createReadStream(file).pipe(res);
});

// Chrome --remote-debugging-pipe sends NUL-delimited CDP JSON on descriptors 3/4.
function connect(browser, errors) {
    let id = 0, buffer = '';
    const pending = new Map();
    browser.stdio[4].setEncoding('utf8').on('data', chunk => {
        buffer += chunk;
        let pos;
        while ((pos = buffer.indexOf('\0')) !== -1) {
            const msg = JSON.parse(buffer.slice(0, pos));
            buffer = buffer.slice(pos + 1);
            if (msg.id) {
                pending.get(msg.id)?.(msg);
                pending.delete(msg.id);
                continue;
            }
            const p = msg.params;
            let level, text;
            if (msg.method === 'Runtime.consoleAPICalled') {
                level = p.type;
                text = p.args.map(a => a.value ?? a.description).join(' ');
            } else if (msg.method === 'Runtime.exceptionThrown') {
                level = 'error';
                text = p.exceptionDetails.exception?.description || p.exceptionDetails.text;
            } else if (msg.method === 'Log.entryAdded') {
                ({level, text} = p.entry);
            } else continue;
            console.log('[' + level + ']', text);
            if ((level === 'error' && !/^\s*(WARNING:|at:)/.test(text)) ||
                /SCRIPT ERROR:|^ERROR:/.test(text)) errors.push(text);
        }
    });
    browser.stdio[4].on('end', () => {
        for (const done of pending.values()) done({error: 'Chrome closed CDP'});
        pending.clear();
    });
    return (method, params = {}, sessionId) => new Promise((resolve, reject) => {
        const request = {id: ++id, method, params, sessionId};
        const timeout = setTimeout(() => reject(Error('Timeout: ' + method)), 60000);
        pending.set(id, msg => {
            clearTimeout(timeout);
            if (msg.error) reject(Error(method + ' ' + JSON.stringify(msg.error)));
            else resolve(msg.result);
        });
        browser.stdio[3].write(JSON.stringify(request) + '\0');
    });
}

async function verify(send, errors) {
    console.log((await send('Browser.getVersion')).product);
    const {targetId} = await send('Target.createTarget', {url: 'about:blank'});
    const {sessionId} = await send('Target.attachToTarget', {targetId, flatten: true});
    const call = (method, params) => send(method, params, sessionId);
    const evaluate = async expression => {
        const {result, exceptionDetails} = await call('Runtime.evaluate',
            {expression, returnByValue: true, awaitPromise: true});
        if (exceptionDetails) throw Error(exceptionDetails.exception?.description || exceptionDetails.text);
        return result.value;
    };
    const shot = async name => {
        const {data} = await call('Page.captureScreenshot', {format: 'png'});
        fs.writeFileSync(path.join(out, name + '.png'), Buffer.from(data, 'base64'));
        return data;
    };
    const key = (type, code, key, vk) => call('Input.dispatchKeyEvent',
        {type, code, key, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: vk});
    const wait = async (condition, seconds) => {
        const deadline = Date.now() + seconds * 1000;
        do {
            if (await evaluate(condition)) return;
            await delay(150);
        } while (Date.now() < deadline);
        await shot('failed');
        throw Error('Timed out waiting for ' + condition);
    };
    for (const domain of ['Page', 'Log', 'Runtime']) await call(domain + '.enable');
    await call('Emulation.setDeviceMetricsOverride', {width, height, deviceScaleFactor: 1, mobile});
    if(mobile) await call('Emulation.setTouchEmulationEnabled',{enabled:true,maxTouchPoints:5});
    const fourteen = process.argv.includes("--fourteen");
    const nine = process.argv.includes('--nine');
    const url = 'http://127.0.0.1:' + server.address().port + '/index.html' + (fourteen ? '?class=14' : nine ? '?class=9' : '');
    console.log(url, width + 'x' + height, 'index.pck', hosted ? 'split' : fs.statSync(path.join(root, 'index.pck')).size);
    const start = Date.now();
    await call('Page.navigate', {url});
    await wait('!!document.querySelector("canvas") && !document.getElementById("status")', 90);
    console.log('Godot splash removed after', (Date.now() - start) / 1000, 's');
    console.log('WebGL renderer:', await evaluate(`(() => {
        const gl = document.querySelector('canvas').getContext('webgl2');
        const ext = gl.getExtension('WEBGL_debug_renderer_info');
        return gl.getParameter(ext ? ext.UNMASKED_RENDERER_WEBGL : gl.RENDERER);
    })()`));
    await evaluate('new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => r(true))))');
    await shot('start');
    console.log('Start screenshot received after', (Date.now() - start) / 1000, 's');
    if (mobile) {
        async function touch(type,x,y) {
            await call('Input.dispatchTouchEvent',{type,touchPoints:type==='touchEnd'?[]:[{x,y,id:1}]});
        }
        const scale = Math.min(width,height)/396;
        await touch('touchStart',203*scale,42*scale);
        await touch('touchEnd');
        await delay(600);
        await shot('landing');
        await touch('touchStart',90*scale,height-90*scale);
        await touch('touchMove',90*scale,height-137*scale);
        await delay(1900);
        await touch('touchEnd');
        await delay(400);
        await touch('touchStart',width*.86,height*.44);
        for(let i=1;i<=8;i++) await touch('touchMove',width*.86-i*22*scale,height*.44);
        await touch('touchEnd');
        await delay(400);
        await shot('look');
        if(errors.length) throw Error('Console errors: '+errors.length);
        console.log('Touch test complete. Inspect landing.png and look.png');
        return;
    }
    for (const type of ['mousePressed', 'mouseReleased'])
        await call('Input.dispatchMouseEvent', {type, x: width/2, y: height/2, button:'left', clickCount:1});
    await wait('document.pointerLockElement === document.querySelector("canvas")', 8);
    console.log('Pointer lock active');
    await delay(700);
    if (fourteen) {
        await key('rawKeyDown','KeyH','h',72);
        await key('keyUp','KeyH','h',72);
        await delay(400);
        await shot('entry');
        await key('rawKeyDown','KeyW','w',87);
        await delay(1420);
        await key('keyUp','KeyW','w',87);
        await delay(530);
        await shot('inside');
        if (errors.length) throw Error('Console errors: ' + errors.length);
        console.log('Class 14 route finished. Inspect entry.png and inside.png');
        return;
    }
    const before = await shot('entry');
    await key('rawKeyDown', 'KeyW', 'w', 87);
    const sample = await evaluate(`new Promise(done => {
        const t = performance.now();
        let frames = 0;
        function frame() {
            const elapsed = performance.now() - t;
            frames++;
            if (elapsed < 3000) requestAnimationFrame(frame);
            else done({frames, elapsed});
        }
        requestAnimationFrame(frame);
    })`);
    await key('keyUp', 'KeyW', 'w', 87);
    console.log('W held for', sample.elapsed.toFixed(0), 'ms. Browser RAF/s',
        (sample.frames * 1000 / sample.elapsed).toFixed(1), '(not engine FPS)');
    await delay(400);
    const after = await shot('walk');
    if (nine) {
        await key('rawKeyDown','KeyH','h',72);
        await key('keyUp','KeyH','h',72);
        await key('rawKeyDown','KeyW','w',87);
        await delay(870);
        await key('keyUp','KeyW','w',87);
        await delay(500);
        await shot('vestibule');
        if (errors.length) throw Error('Console errors: ' + errors.length);
        console.log('Teaching entrance run finished. Inspect vestibule.png');
        return;
    }
    // Cross the south gate in a straight line. Stop well before the planter.
    await key('rawKeyDown', 'ShiftLeft', 'Shift', 16);
    await key('rawKeyDown', 'KeyW', 'W', 87);
    await delay(4800);
    await key('keyUp', 'KeyW', 'W', 87);
    await key('keyUp', 'ShiftLeft', 'Shift', 16);
    await delay(450);
    await shot('inside');
    console.log('Sent Shift + W for 4.8s; inspect inside.png');
    await key('rawKeyDown', 'Space', ' ', 32);
    await delay(320);
    await shot('jump');
    await key('keyUp', 'Space', ' ', 32);
    await delay(650);
    await key('rawKeyDown', 'ControlLeft', 'Control', 17);
    await delay(430);
    await shot('crouch');
    await key('keyUp', 'ControlLeft', 'Control', 17);
    await delay(350);
    if (process.argv.includes('--corner')) {
        // Manual-review route for the northeast teaching court. Use the same
        // keys as a visitor. No debug hooks or position changes in the game.
        const run = async (letter,ms) => {
            const args=['Key'+letter,letter,letter.charCodeAt(0)];
            await key('rawKeyDown',...args);
            await delay(ms);
            await key('keyUp',...args);
            await delay(400);
        };
        await key('rawKeyDown','KeyH','h',72);
        await key('keyUp','KeyH','h',72);
        await key('rawKeyDown','ShiftLeft','Shift',16);
        await run('D',1080);
        await run('W',23180);
        await shot('plaza_approach');
        await run('D',7290);
        await key('keyUp','ShiftLeft','Shift',16);
        await shot('court_approach');
        const turn = async (dx,dy) => {
            await call('Input.dispatchMouseEvent', {type:'mouseMoved', x:width/2, y:height/2,
                movementX:Math.round(dx*width/1280), movementY:Math.round(dy*height/720)});
            await delay(420);
        };
        await turn(482,-148);
        await shot('court');
        console.log('Keyboard route to teaching court complete. Inspect court.png');
    }
    await key('rawKeyDown', 'Escape', 'Escape', 27);
    await key('keyUp', 'Escape', 'Escape', 27);
    await wait('document.pointerLockElement === null', 6);
    console.log('Escape released pointer');
    await delay(400);
    await shot('escape');

    // Compare the centre/lower viewport without HUD labels or pointer lock banners.
    const change = await evaluate(`(async () => {
        const ctx = new OffscreenCanvas(160, 90).getContext("2d", {willReadFrequently:true});
        async function sample(png) {
            const im = new Image();
            im.src = "data:image/png;base64," + png;
            await im.decode();
            ctx.drawImage(im, 0, 0, 160, 90);
            return ctx.getImageData(12, 30, 136, 50).data;
        }
        const a = await sample("${before}"), b = await sample("${after}");
        let changed = 0;
        for (let i=0; i<a.length; i+=4) {
            if (Math.abs(a[i]-b[i])+Math.abs(a[i+1]-b[i+1])+Math.abs(a[i+2]-b[i+2]) > 30) changed++;
        }
        return 400 * changed / a.length;
    })()`);
    console.log('Viewport pixels changed after W:', change.toFixed(1) + '%');
    if (change < 3) throw Error('No convincing movement. Inspect entry.png and walk.png');
    if (errors.length) throw Error('Console errors: ' + errors.length);
    console.log('PASS', out);
}

async function main() {
    fs.mkdirSync(out, {recursive: true});
    server.listen(0, '127.0.0.1');
    await once(server, 'listening');
    const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'campus-cdp-'));
    const args = ['--user-data-dir=' + profile, '--remote-debugging-pipe',
        '--no-first-run', '--no-default-browser-check', '--disable-background-networking',
        '--disable-dev-shm-usage', '--mute-audio', '--window-size=' + width + ',' + height];
    if (!process.argv.includes('--headed')) args.push('--headless=new');
    if (process.argv.includes('--gl')) args.push('--use-angle=gl');
    if (process.env.SOFTWARE) args.push('--use-angle=swiftshader', '--enable-unsafe-swiftshader');
    const browser = spawn(process.env.CHROME || 'google-chrome', [...args, 'about:blank'],
        {stdio: ['ignore', 'ignore', 'pipe', 'pipe', 'pipe']});
    let diagnostic = '';
    browser.stderr.on('data', chunk => { diagnostic = (diagnostic + chunk).slice(-3000); });
    const exited = new Promise(resolve => browser.once('close', resolve));
    try {
        await once(browser, 'spawn');
        const errors = [];
        await verify(connect(browser, errors), errors);
    } catch (error) {
        console.error(diagnostic);
        throw error;
    } finally {
        if (browser.pid && browser.exitCode === null && browser.signalCode === null) browser.kill('SIGTERM');
        const kill = setTimeout(() => browser.kill('SIGKILL'), 5000);
        await exited;
        clearTimeout(kill);
        fs.rmSync(profile, {recursive: true, force: true, maxRetries: 4});
    }
}
main().catch(error => { console.error(error); process.exitCode = 1; }).finally(() => server.close());
