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
const timing = {textContent: ''};
const identity = {textContent: ''};
const caption = {textContent: ''};
const receipt = {textContent: ''};
const timers = new Map();
const listeners = {};
let now = start;
let nextTimer = 0;
let receive, connection;
const listen = (name, callback) => { listeners[name] = callback; };

function loadOverlay(withReceipt) {
    const elements = {overlay, qrDisplay: display, overlayTiming: timing, overlayIdentity: identity, overlayCaption: caption};
    if (withReceipt) elements.overlayReceipt = receipt;
    vm.runInNewContext(script, {
        Date: class extends Date { static now() { return now; } },
        document: {
            getElementById: id => elements[id],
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
}
loadOverlay(false);

function frame(expires, decode = async () => {}, data = {}) {
    return receive({qr_data: {expires_at: expires, ...data}, qr_image: {decode}});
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
    const oldDecode = frame('2026-01-10T12:00:06Z', () => new Promise(resolve => { finish = resolve; }),
        {timestamp: '2026-01-10T12:00:01Z', sequence_number: 41});
    assert.equal(timing.textContent, '');
    await frame('2026-01-10T12:00:07Z', undefined,
        {timestamp: '2026-01-10T13:00:02.123456+01:00', sequence_number: 42});
    assert.equal(timing.textContent, 'Issued 12:00:02 UTC · #42');
    const newerImage = display.image;
    finish();
    await oldDecode;
    assert.equal(display.image, newerImage);
    assert.equal(timing.textContent, 'Issued 12:00:02 UTC · #42');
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

async function testTimingFields() {
    for (const [data, expected] of [
        [{timestamp: '2026-01-10T12:34:56'}, 'Issued 12:34:56 UTC'],
        [{timestamp: 'bad', sequence_number: 0}, '#0'],
        [{timestamp: '2026-01-10T00:30:01+01:00', sequence_number: '20'}, 'Issued 23:30:01 UTC'],
        [{sequence_number: Number.MAX_SAFE_INTEGER + 1}, ''],
        [{sequence_number: -2}, ''],
        [{}, ''],
    ]) {
        await frame(undefined, undefined, data);
        assert.equal(timing.textContent, expected);
    }
}

async function testReceipt() {
    const envelope = {
        user_data: {title: 'QR Live Protocol'},
        event_id: 'sample',
        issuer_id: 'camera',
        timestamp: '2026-01-10T13:34:56+01:00',
        sequence_number: 1234,
        signature_algorithm: 'ecdsa',
        digital_signature: '30640230' + '11'.repeat(48) + '0230' + '22'.repeat(48),
    };
    now = Date.parse('2026-01-10T12:34:57Z');
    const expires = '2026-01-10T13:35:26+01:00';
    await frame(expires, undefined, envelope);
    assert.equal(identity.textContent, 'QR Live Protocol · camera');
    assert.equal(timing.textContent, 'Issued 12:34:56 UTC · #1234');
    connection(false);
    loadOverlay(true);

    let finish;
    const slow = frame('2026-01-10T12:36:12Z', () => new Promise(resolve => { finish = resolve; }),
        {...envelope, issuer_id: 'older', sequence_number: 1233});
    await frame(expires, undefined, envelope);
    finish();
    await slow;
    assert.equal(identity.textContent, 'QR Live Protocol · Issuer camera');
    assert.equal(timing.textContent, 'Issued 12:34:56 UTC · Update 1234');
    assert.equal(receipt.textContent, 'Expires 12:35:26 UTC · ECDSA signature');

    for (const fields of [
        {digital_signature: undefined}, {digital_signature: 'not hex'}, {signature_algorithm: 'unknown'},
        {_encrypted_fields: ['digital_signature']}, {_encrypted_fields: ['signature_algorithm']},
    ]) {
        await frame(expires, undefined, {...envelope, ...fields});
        assert.equal(receipt.textContent, 'Expires 12:35:26 UTC');
    }
    await frame(undefined, undefined, {...envelope, signature_algorithm: 'rsa', digital_signature: 'aa'.repeat(256),
        _encrypted_fields: ['issuer_id', 'user_data', 'timestamp', 'sequence_number']});
    assert.equal(identity.textContent, 'sample');
    assert.equal(timing.textContent, '');
    assert.equal(receipt.textContent, 'RSA signature');
    assert.equal(caption.textContent, '');
    await frame(undefined, undefined, {});
    assert.equal(identity.textContent, '');
    assert.equal(receipt.textContent, '');
    const before = display.image;
    for (const hidden of [3, [false], ['expires_at']]) {
        await frame(expires, undefined, {...envelope, _encrypted_fields: hidden});
        assert.equal(display.image, before);
        assert.equal(receipt.textContent, '');
    }
}

testExpiry().then(testTimingFields).then(testReceipt).catch(error => { console.error(error); process.exitCode = 1; });
