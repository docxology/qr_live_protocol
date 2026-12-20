# Streaming integration

## OBS Studio integration

1. Run `qrlp live --no-browser`.
2. Add a **Browser** source in OBS at `http://localhost:8080/overlay?details=1`. Start with an 800 × 800 browser viewport. At that viewport, the white card is 600 CSS pixels wide. The QR image has padding inside the card, and the card scales with the viewport. Set the source's OBS page permissions to **No access to OBS**.
3. Add your webcam below the Browser Source and position the QR away from your face. For a 1920 × 1080 scene, put the webcam on the left and the overlay viewport on the right. Leave the Browser Source at its native scale when possible.
4. Scan the QR from a recording or a preview at the resolution and bitrate viewers will see.
5. Use the form on `http://localhost:8080/viewer` to change the text included in subsequent codes. If configured, enter the admin token there.

The overlay receives updates through native Server-Sent Events. Add `?details=1` for a compact title or event label, issuer, and public caption. Use plain `/overlay` for the QR alone. The operator form and diagnostics are separate at `/viewer` and `/improve`.

Use `/overlay?details=1&timing=1` to add the displayed code's issue time in UTC and sequence number, for example `Issued 12:34:56 UTC · #1234`. This row updates with each displayed frame. Each value appears when its field is available.

Use `/overlay?details=1&timing=1&receipt=1` for a camera overlay that names the issuer, labels the sequence as `Update 1234`, and shows the payload's expiry and declared signature scheme, for example `Expires 12:35:26 UTC · ECDSA signature`. The scheme appears when the payload contains a digital signature and declares a supported algorithm. To authenticate the payload, scan the QR and run the verifier with the issuer's public pin.

The overlay uses the browser clock to hide the current card at its declared `expires_at`, even when the producer stops generating frames while the event stream stays connected. A fresh frame displays the card again. Verify the scanned payload against the trusted issuer key to check its signature and freshness.

## Operating the display

Use `qrlp live --interval 10` for a slower cadence. Larger payloads and higher error correction need denser symbols. Keep user input short and test the final output with representative devices. For payloads that do not fit a single symbol, explicitly use the chunk API and a receiver that can collect the parts. The standard OBS overlay displays one QR at a time.

The default server is for a local operator and browser sources on the same machine. A remote viewer or public deployment needs a separately configured TLS and access-control layer, a private admin token, and a review of which HTTP endpoints and origins are exposed. The viewer URL contains public QR data; it does not require a signing key.

## Check a signed live frame

Start with a local `live.json`. Set `security_settings.key_dir` to a private
directory on the producer. If omitted, the key directory is `~/.qrlp/keys`.
Use that configuration for both key generation and live mode:

```sh
qrlp --config live.json keys generate --algorithm ecdsa --public-key-output issuer.pem
```

In `live.json`, set `security_settings.sign_qr_data` to `true`,
`signature_algorithm` to `ecdsa`, `issuer_id` to your issuer, and
`signing_key_id` to the ID printed by the key command. Start the producer
with `qrlp --config live.json live --no-browser`. Share the issuer's public
PEM with the verifier through an authenticated channel.

On the verifier, replace `studio.example` and `KEY_ID` with the configured
issuer and printed ID. Register the public key before scanning.

```sh
qrlp trust add --issuer studio.example --key-id KEY_ID --algorithm ecdsa \
  --public-key issuer.pem --store trusted-issuers.json
```

Wait for the viewer to show a QR. Enabled chain lookups run in the
background, so early frames may have fewer hashes. A frame can be generated
without chain hashes when the sources are disabled or unavailable. Submit a
short test message, then scan a later frame that displays it. Save the
scanner's decoded text as `scanned.json`. For an automated scan, decode
`qr_image` and compare the resulting wire text to `qr_json` from the same
snapshot response.

```sh
qrlp verify --file scanned.json --trust-store trusted-issuers.json --strict --json-output
```

Pass the trust file explicitly. The CLI does not search for a default trust
file. Check that `signature_verified` is true, `trust_mode` is
`public_signature`, and `valid` is true.

If the producer leaves `security_settings.qr_ttl_seconds` unset, the frame
lifetime uses its `verification_settings.max_time_drift` rounded down to
whole seconds. The default is 30 seconds. For a slower workflow, set the
producer's TTL and an appropriate verifier drift limit before the test.
The verifier still enforces the signed expiry. For an OBS acceptance test, scan the composed scene or a recording at the resolution viewers will receive.

## Record a webcam take with signed metadata

Keep the title, take ID, and other public labels compact. Adapt this example using the producer key directory and ID from the previous section. The viewer form can change the caption between takes. To change other config fields, restart the producer before the next take.

```json
{
  "update_interval": 5,
  "live_user_data": {
    "title": "Proof in the Frame",
    "series": "QR Webcam Lab",
    "take": "01",
    "tags": ["webcam", "signed"],
    "user_text": "Rolling signed frames"
  },
  "security_settings": {
    "issuer_id": "studio.example",
    "event_id": "webcam-lab",
    "key_dir": "/path/to/private/qrlp-keys",
    "signing_key_id": "KEY_ID",
    "sign_qr_data": true,
    "signature_algorithm": "ecdsa",
    "qr_ttl_seconds": 120
  }
}
```

Record a short local clip with the same resolution, scene layout, and encoder settings as your final take. Extract a still from a settled frame and decode the QR from that still. For example, `ffmpeg -ss 3 -i clip.mkv -frames:v 1 frame.png` writes a frame at about three seconds. Check the decoded title, take ID, and message. Verify the exact text against your pinned public key before it expires. For a 120-second test expiry, use an explicit `--tolerance 120` if verification will take more than 30 seconds. [OBS Browser Source settings](https://obsproject.com/kb/browser-source).

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Browser Source cannot connect | Confirm the port printed by `qrlp live` and that OBS is on the same host. |
| Page stays on “Waiting for QR” | Check the terminal for provider timeouts, QR capacity errors, or a failed key configuration. Use the [offline profile](CONFIGURATION.md#configuration-file-format) to isolate provider failures. |
| Scan fails from a recording | Increase visible size and contrast, lower payload length, and check the platform's downscaled output. |
| Code is readable but verification fails | Check clock drift, expiry, trusted issuer/key ID, and decryption key. Use `qrlp verify --file payload.json --trust-store trusted-issuers.json --json-output --strict` to inspect the result. |
| Updating input returns unauthorized | Use the form on `/viewer` with the configured token. Cross-origin requests and unauthenticated updates on nonlocal bindings are restricted. |

## Custom web interface

Use `GET /api/qr/current` for one snapshot or `GET /api/qr/events` for a
live feed of the latest frame. Both carry the same image and wire text
together. See the [snapshot contract](API.md#qr-snapshots) and the
[Socket.IO reference](API.md#socketio-api) for custom viewers.
