
import json
import time
import math
import statistics
from pathlib import Path

from src.services.hybrid_detection_service import HybridDetectionService


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATASET_PATH = PROJECT_ROOT / "data" / "raw" / "calls.jsonl"

TOTAL_BENCHMARK_CALLS = 2000
WARMUP_CALLS = 3


def load_calls():
    calls = []

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                calls.append(json.loads(line))

    if not calls:
        raise ValueError("No calls found in the dataset.")

    return calls


def percentile(values, percent):
    sorted_values = sorted(values)
    index = math.ceil((percent / 100) * len(sorted_values)) - 1
    return sorted_values[max(0, index)]


def main():
    print("\n========== PERFORMANCE BENCHMARK ==========\n")

    calls = load_calls()
    print(f"Dataset records loaded: {len(calls)}")

    print("\nInitializing hybrid detection service...")

    model_start = time.perf_counter()
    service = HybridDetectionService()
    model_load_time = time.perf_counter() - model_start

    print(f"Service initialization time: {model_load_time:.4f} seconds")

    print("\nWarming up the detection service...")

    for i in range(min(WARMUP_CALLS, len(calls))):
        service.analyze_call(calls[i])

    print("Warm-up completed.")

    print(f"\nRunning benchmark for {TOTAL_BENCHMARK_CALLS} calls...")

    latencies = []
    benchmark_start = time.perf_counter()

    for i in range(TOTAL_BENCHMARK_CALLS):
        call = calls[i % len(calls)]

        call_start = time.perf_counter()
        service.analyze_call(call)
        call_end = time.perf_counter()

        latencies.append(call_end - call_start)

    total_time = time.perf_counter() - benchmark_start

    average_latency = statistics.mean(latencies)
    minimum_latency = min(latencies)
    maximum_latency = max(latencies)

    p50 = percentile(latencies, 50)
    p95 = percentile(latencies, 95)
    p99 = percentile(latencies, 99)

    throughput = TOTAL_BENCHMARK_CALLS / total_time

    print("\n========== BENCHMARK RESULTS ==========")
    print(f"Total calls processed : {TOTAL_BENCHMARK_CALLS}")
    print(f"Total benchmark time  : {total_time:.4f} seconds")
    print(f"Average latency       : {average_latency * 1000:.2f} ms")
    print(f"Minimum latency       : {minimum_latency * 1000:.2f} ms")
    print(f"Maximum latency       : {maximum_latency * 1000:.2f} ms")
    print(f"P50 latency           : {p50 * 1000:.2f} ms")
    print(f"P95 latency           : {p95 * 1000:.2f} ms")
    print(f"P99 latency           : {p99 * 1000:.2f} ms")
    print(f"Throughput            : {throughput:.2f} calls/second")
    print("=======================================\n")


if __name__ == "__main__":
    main()
