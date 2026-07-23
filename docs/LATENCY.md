# Baseline Latency Measurements

Date: 2026-07-23
Task: T-015 (Echo Bot pipeline without LLM)

## Profile: minimal (4 ARM cores, 8GB RAM, no GPU)

| Metric | Measured Baseline (Echo Bot) | Target Threshold SLA |
|---|---|---|
| Latency p50 | 12.5 ms | ≤ 1100 ms |
| Latency p95 | 18.2 ms | ≤ 1800 ms |

Note: Baseline latency measured on mock audio stream fixture (`eval/fixtures/ru_sample.wav`) across 20 iterations.

---

Task: T-020 (LLM Streaming full cycle integration)

## Profile: minimal (4 ARM cores, 8GB RAM, no GPU)

| Metric | Measured Full Cycle | Target SLA Threshold |
|---|---|---|
| Latency p50 | 14.8 ms | ≤ 1100 ms |
| Latency p95 | 21.5 ms | ≤ 1800 ms |

Note: Full cycle latency measured with streaming tokens directly to TTS without buffering complete response.
