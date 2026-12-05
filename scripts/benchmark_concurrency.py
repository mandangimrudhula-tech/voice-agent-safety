
import json
import time
import statistics
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

from src.services.hybrid_detection_service import HybridDetectionService


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATASET_PATH = PROJECT_ROOT / "data" / "raw" / "calls.jsonl"

TOTAL_CALLS = 1000
WORKER_COUNTS = [1, 5, 10, 20]


def load_calls():
    calls = []

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                calls.append(json.loads(line))

    if not calls:
        raise ValueError("Dataset is empty.")

    return calls


def run_benchmark(service, calls, workers):
    latencies = []
    errors = 0

    start_time = time.perf_counter()

    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = []

        for i in range(TOTAL_CALLS):
            call = calls[i % len(calls)]

            futures.append(
                executor.submit(process_call, service, call)
            )

        for future in as_completed(futures):
            try:
                latency = future.result()
                latencies.append(latency)
            except Exception as error:
                errors += 1
                print(f"Call failed: {error}")

    total_time = time.perf_counter() - start_time

    successful_calls = len(latencies)
    throughput = successful_calls / total_time if total_time else 0

    return {
        "workers": workers,
        "successful_calls": successful_calls,
        "errors": errors,
        "total_time": total_time,
        "average_latency": statistics.mean(latencies) if latencies else 0,
        "p95_latency": sorted(latencies)[
            min(len(latencies) - 1, int(len(latencies) * 0.95))
        ] if latencies else 0,
        "throughput": throughput
    }


def process_call(service, call):
    start = time.perf_counter()
    service.analyze_call(call)
    return time.perf_counter() - start


def main():
    print("\n========== CONCURRENT LOAD BENCHMARK ==========\n")

    calls = load_calls()
    print(f"Dataset records loaded: {len(calls)}")

    print("\nInitializing detection service...")
    service = HybridDetectionService()

    print("\nWarming up...")
    for i in range(min(5, len(calls))):
        service.analyze_call(calls[i])

    print("Warm-up completed.")

    print(f"\nTotal benchmark calls: {TOTAL_CALLS}")

    results = []

    for workers in WORKER_COUNTS:
        print(f"\nTesting with {workers} worker(s)...")

        result = run_benchmark(service, calls, workers)
        results.append(result)

        print(f"Successful calls : {result['successful_calls']}")
        print(f"Errors           : {result['errors']}")
        print(f"Total time       : {result['total_time']:.4f} seconds")
        print(f"Average latency  : {result['average_latency'] * 1000:.2f} ms")
        print(f"P95 latency      : {result['p95_latency'] * 1000:.2f} ms")
        print(f"Throughput       : {result['throughput']:.2f} calls/second")

    print("\n========== FINAL COMPARISON ==========")
    print("Workers | Throughput | Avg Latency | P95 Latency | Errors")

    for result in results:
        print(
            f"{result['workers']:7} | "
            f"{result['throughput']:10.2f} | "
            f"{result['average_latency'] * 1000:11.2f} ms | "
            f"{result['p95_latency'] * 1000:11.2f} ms | "
            f"{result['errors']:6}"
        )

    print("======================================\n")


if __name__ == "__main__":
    main()
