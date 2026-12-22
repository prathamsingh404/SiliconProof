# SKY130HD example campaign

Ran the approved references in an unprivileged Ubuntu 24.04 WSL sandbox. The hosted physical job stopped during Bubblewrap startup. That infrastructure failure contributes no design result. The hosted extended evaluation completed separately.

At 45 seconds per tool, 11 designs passed, two timed out and 11 lacked the clock and period required by the flow. Only the two timeouts were run again with a separate 180-second limit. The timing and router columns use the completed run, including the longer retries. Power is vectorless and timing uses the extracted routed network. These checks do not establish signoff or post-route equivalence.

| Design | 45 s | 180 s retry | Area (µm²) | Setup (ns) | Hold (ns) | Router violations | Power (µW) |
|---|---|---|---:|---:|---:|---:|---:|
| alu | UNSUPPORTED | — | — | — | — | — | — |
| comparator | UNSUPPORTED | — | — | — | — | — | — |
| counter | PASS | — | 140.0 | 8.89 | 0.34 | 0 | 38.7 |
| elastic | PASS | — | 203.0 | 8.38 | 0.33 | 0 | 48.7 |
| fifo | PASS | — | 597.0 | 8.48 | 0.29 | 0 | 154.0 |
| fixed | UNSUPPORTED | — | — | — | — | — | — |
| lfsr | PASS | — | 168.0 | 8.91 | 0.34 | 0 | 38.6 |
| lookahead | UNSUPPORTED | — | — | — | — | — | — |
| multiply | TIMEOUT | PASS | 552.0 | 8.05 | 0.31 | 0 | 80.9 |
| mux | UNSUPPORTED | — | — | — | — | — | — |
| popcount | UNSUPPORTED | — | — | — | — | — | — |
| priority_encoder | UNSUPPORTED | — | — | — | — | — | — |
| pwm | PASS | — | 173.0 | 8.86 | 0.33 | 0 | 40.3 |
| regfile | PASS | — | 475.0 | 8.61 | 0.31 | 0 | 89.0 |
| ripple | UNSUPPORTED | — | — | — | — | — | — |
| round_robin | PASS | — | 123.0 | 8.97 | 0.35 | 0 | 38.0 |
| saturating | UNSUPPORTED | — | — | — | — | — | — |
| sequence_detector | PASS | — | 113.0 | 8.98 | 0.34 | 0 | 36.3 |
| shifter | UNSUPPORTED | — | — | — | — | — | — |
| signed_unit | UNSUPPORTED | — | — | — | — | — | — |
| skid | TIMEOUT | PASS | 398.0 | 8.54 | 0.31 | 0 | 78.6 |
| timer | PASS | — | 196.0 | 8.41 | 0.35 | 0 | 43.4 |
| uart | PASS | — | 523.0 | 5.94 | 0.29 | 0 | 227.0 |
| updown | PASS | — | 216.0 | 8.8 | 0.33 | 0 | 47.2 |

## Reproduction

After sourcing the toolchain and SKY130 setup scripts in a supported Linux virtual environment, run each command separately. Each destination must be new. A timeout causes a nonzero exit after all selected cases are recorded.

```bash
python scripts/physical_examples.py runs/physical-all
python scripts/physical_examples.py runs/physical-long --timeout 180 --only multiply skid
```
