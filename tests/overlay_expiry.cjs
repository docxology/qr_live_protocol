// Run the OBS overlay's inline script with a deterministic browser clock and image decoder.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const html = fs.readFileSync(path.join(__dirname, '../templates/overlay.html'), 'utf8');
const script = html.match(/<script\b[^>]*>([\s\S]*?)<\/script>/)[1];
const start = Date.parse('2026-01-10T12:00:00Z');
const overlay = {hidden: true};
const display = {replaceChildren(image) { this.image = image; }};
const timers = new Map();
const listeners = {};
let now = start;
let nextTimer = 0;
let receive, connection;
const listen = (name, callback) => { listeners[name] = callback; };

vm.runInNewContext(script, {
    Date: {now: () => now, parse: Date.parse},
    document: {
        getElementById: id => ({overlay, qrDisplay: display})[id],
        addEventListener: listen,
    },
    window: {
        setTimeout(callback, delay) {
            timers.set(++nextTimer, {callback, at: now + delay});
            return nextTimer;
        },
        clearTimeout: id => timers.delete(id),
        addEventListener: listen,
    },
    qrlpLive: {
        createImage: image => image,
        connect(onFrame, onConnection) { receive = onFrame; connection = onConnection; },
    },
});

function frame(expires, decode = async () => {}) {
    return receive({qr_data: {expires_at: expires}, qr_image: {decode}});
}
function nextExpiry() {
    assert.equal(timers.size, 1, 'a visible expiring card needs an expiry timer');
    const [id, timer] = timers.entries().next().value;
    timers.delete(id);
    now = timer.at;
    timer.callback();
}

async function testExpiry() {
    // Python's six-digit fractional seconds, explicit offset, and a stalled SSE stream.
    await frame('2026-01-10T13:00:01.500000+01:00');
    assert.equal(overlay.hidden, false);
    nextExpiry();
    assert.equal(now, start + 1500);
    assert.equal(overlay.hidden, true);

    await frame(new Date(now - 1000).toISOString());
    await frame('invalid');
    assert.equal(overlay.hidden, true);
    assert.equal(timers.size, 0);

    // An image that finishes decoding after expiry must never appear.
    let finish;
    const slow = frame('2026-01-10T12:00:02Z', () => new Promise(resolve => { finish = resolve; }));
    now = start + 3000;
    finish();
    await slow;
    assert.equal(overlay.hidden, true);

    await frame('2026-01-10T12:00:04'); // Unzoned protocol timestamps use UTC.
    const staleCallback = [...timers.values()][0].callback;
    await frame('2026-01-10T12:00:05Z');
    now = start + 4100;
    staleCallback();
    assert.equal(overlay.hidden, false);
    assert.equal(timers.size, 1);
    now = start + 5100; // Browser resumes before its throttled timers run.
    listeners.visibilitychange();
    assert.equal(overlay.hidden, true);

    // A slower old decode cannot replace a newer card or give it the old expiry.
    const oldDecode = frame('2026-01-10T12:00:06Z', () => new Promise(resolve => { finish = resolve; }));
    await frame('2026-01-10T12:00:07Z');
    const newerImage = display.image;
    finish();
    await oldDecode;
    assert.equal(display.image, newerImage);
    assert.equal([...timers.values()][0].at, start + 7000);

    // Missing/null expiry keeps the legacy card until disconnect or replacement.
    for (const expiry of [undefined, null]) {
        await frame(expiry);
        listeners.pageshow();
        assert.equal(overlay.hidden, false);
        assert.equal(timers.size, 0);
    }
    const pending = frame(undefined, () => new Promise(resolve => { finish = resolve; }));
    connection(false);
    finish();
    await pending;
    assert.equal(overlay.hidden, true);
}

testExpiry().catch(error => { console.error(error); process.exitCode = 1; });
