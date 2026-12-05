
# Concurrency Benchmark Results

## Configuration
- Total calls per workload: 1000
- Detection service: Hybrid detection
- Execution: ThreadPoolExecutor
- Dataset: 21 sample calls
- Workloads: 1, 5, 10 and 20 workers

## Results

| Workers | Throughput (calls/s) | Average Latency (ms) | P95 (ms) | Errors |
|---|---:|---:|---:|---:|
| 1 | 65.41 | 15.24 | 29.77 | 0 |
| 5 | 60.25 | 82.79 | 142.61 | 0 |
| 10 | 53.53 | 186.09 | 319.35 | 0 |
| 20 | 48.94 | 405.56 | 707.30 | 0 |

## Observations

All 1000 calls completed successfully in each workload,
with no processing errors.

Increasing the worker count increased average latency
and reduced throughput in this local test.

This suggests CPU contention and model inference overhead
may limit thread-based scaling.

## Limitations

This test measures concurrent execution within a single
Python process. It is not a distributed load test or a
production API benchmark.

The results do not establish production readiness for
100,000 daily calls.

Further evaluation should include API-level load testing,
CPU and memory monitoring, database operations and
multiple process or worker configurations.
