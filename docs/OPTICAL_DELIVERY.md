# Evaluate QR delivery and update timing

Use the simulator to compare modeled drops and late arrivals. Use the update
benchmark to measure local payload preparation. Check actual decoding on a
recording before choosing an update cadence for a stream.

## Simulate optical delivery

```sh
qrlp simulate-live --frames 120 --drop-rate 0.10 --reorder-rate 0.15 --seed 42 --json-output
```

- `frames_produced`, `frames_received`, and `frames_dropped` count attempts
  and deliveries. The received and dropped counts add up to the number produced.
- `gaps_detected`, `gaps_recovered`, and `recovery_rate` summarize the
  recovery controller. A late arrival can fill a detected gap during the
  recovery window. A frame dropped by the simulation never reaches the receiver.
- `adapted_frames_per_second` is the reciprocal of the controller's final
  interval. The simulator uses synthetic bytes and advances without waiting
  for a display, so this field reports a modeled cadence.

A fixed seed makes the sequence of modeled drop and reorder choices repeatable.
Measured encode times and adaptation based on those times can vary. For a custom
Python simulation, `LiveSimulator` accepts a callable encoder and separate
channel, throughput, and recovery configurations. Use the
[API reference](API.md#large-qr-payloads-and-optical-recovery) for chunked
payloads and receiver interfaces.

## Measure local update preparation

```sh
qrlp benchmark-ws --iterations 100 --json-output
```

The benchmark creates one QR snapshot, then repeatedly prepares its update
payload in the same process. It reports average and sorted-sample p50 and p95
latencies in milliseconds, the number of prepared updates per second, and the
serialized payload size. These timings cover payload preparation inside the
process. Compare results with the same revision, iteration count,
dependencies, and hardware.

## Choose a cadence for an OBS recording

Use `qrlp live --interval 10` to request a ten-second update interval.
Test shorter intervals in the actual scene. Keep display size, recording
resolution, bitrate, and payload the same while changing the interval. Check how
many codes can be decoded and record any missed updates. Repeat with the
longest payload and smallest QR display you expect to use. Follow the
[OBS walkthrough](STREAMING.md#obs-studio-integration) to set up the scene.
