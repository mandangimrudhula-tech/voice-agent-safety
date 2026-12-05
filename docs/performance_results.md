
# Performance Benchmark Results

## Test Environment
- Operating System: Windows
- Python: 3.14.0
- Detection: Hybrid rule-based and semantic detection
- Semantic Model: all-MiniLM-L6-v2
- Dataset: 21 sample calls
- Benchmark: Sequential processing

## Results

| Metric | 1000 Calls | 2000 Calls |
|---|---:|---:|
| Total Time | 15.4886 s | 29.0499 s |
| Average Latency | 15.49 ms | 14.52 ms |
| Minimum Latency | 6.56 ms | 6.85 ms |
| Maximum Latency | 57.07 ms | 51.78 ms |
| P50 Latency | 13.84 ms | 12.77 ms |
| P95 Latency | 27.83 ms | 26.87 ms |
| P99 Latency | 37.81 ms | 32.83 ms |
| Throughput | 64.56 calls/s | 68.85 calls/s |

## Observations

The hybrid detection service processed both benchmark workloads
successfully. Average processing latency remained approximately
15 milliseconds per call.

The second benchmark showed slightly higher throughput and lower
average latency. These differences may result from normal runtime
variation.

The semantic model was initialized once per benchmark run.
Its initialization time was approximately 1.42–1.57 seconds.

## Limitations

The benchmark used sequential execution and repeatedly processed
21 sample calls. It did not simulate concurrent users, database
operations, network delays, or production traffic spikes.

Therefore, these measurements represent local detection-engine
performance and do not establish production readiness for
100,000 daily calls.
