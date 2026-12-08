# inferVision

**inferVision** is an observability and diagnostics toolkit for vLLM-powered inference systems. It brings together inference performance metrics, GPU utilization, request-level latency, throughput, and KV-cache statistics to help identify performance bottlenecks and operational inefficiencies.

Rather than simply collecting metrics, inferVision aims to make inference infrastructure easier to understand by translating telemetry into actionable insights — helping engineers understand not just *what* is happening, but *why*.

Real-time monitoring for [vLLM](https://github.com/vllm-project/vllm) deployments using **Prometheus** and **Grafana**. Scrape the metrics vLLM already exposes and get a ready-made dashboard plus alert rules for latency, throughput, queueing, and KV-cache pressure.

```
┌──────────┐  /metrics   ┌────────────┐   PromQL    ┌─────────┐
│  vLLM    │────────────▶│ Prometheus │────────────▶│ Grafana │
│ :8000    │             │   :9090    │             │  :3000  │
└──────────┘             └────────────┘             └─────────┘
                               │
                               └──▶ Alertmanager (optional)
```

## Table of Contents

- [Features](#features)
- [Prerequisites](#prerequisites)
- [Repository Layout](#repository-layout)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [Dashboard Panels](#dashboard-panels)
- [Key Metrics and Queries](#key-metrics-and-queries)
- [Alerting](#alerting)
- [Load Testing](#load-testing)
- [Production Notes](#production-notes)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

## Features

- One-command local stack with Docker Compose
- 15-second scrape interval for near real-time dashboards
- Pre-provisioned Grafana datasource and dashboard (no manual clicking)
- Latency histograms: time to first token (TTFT), inter-token latency, end-to-end latency, queue time
- Throughput: prompt and generation tokens per second, requests per second
- Scheduler health: running, waiting, and preempted requests
- KV-cache utilization and prefix-cache hit rate
- Example Prometheus alert rules (SLO-style)
- Multi-instance support through labels (`model`, `instance`, `replica`)

## Prerequisites

| Requirement | Notes |
|---|---|
| Docker 24+ and Docker Compose v2 | |
| NVIDIA GPU + driver | Required by vLLM |
| [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html) | GPU access inside containers |
| Hugging Face token | Only if the model is gated |

## Repository Layout

```
.
├── docker-compose.yml
├── prometheus/
│   ├── prometheus.yml
├── dashboards/
│   ├── __init__.py
│   ├── health.py
│   ├── inference.py
│   ├── scheduling.py
│   ├── throughput.py  
│   └── utilization.py
│     
├── configure-grafana.py
├── deploy.sh
├── requirements.txt
├── LICENSE
└── README.md
```

## Quick Start

```bash
# 1. Clone
git clone https://github.com/Abhishek-TyRnT/inferVision.git
cd inferVision

# 2. Configure
python -m venv inferVision
source inferVision/bin/activate
pip install -r requirements.txt

# 3. Launch
./deploy.sh

# 4. Verify
curl -s localhost:8000/metrics | head          # vLLM metrics
open http://localhost:9090/targets             # Prometheus targets (all UP)
open http://localhost:3000                     # Grafana (admin / <your password>)

# 5. Setup dashboard
python configure_grafana.py \
    --host localhost \
    --port 3000 \
    --protocol http \
    --user admin \
    --password "$GRAFANA_PASSWORD" \
    --prometheus-url http://prometheus:9090 \
    --datasource-uid prometheus \
    --folder-uid infra \
    --folder-title Infrastructure \
    --wait 60

#Most arguments have sensible defaults, so a minimal invocation only requires the administrator password:

python configure_grafana.py --password "$GRAFANA_PASSWORD"

#Note: The --prometheus-url must be reachable from the Grafana instance, not necessarily from the machine executing the script. Avoid hardcoding administrator credentials; use environment variables or a secrets manager.
```

Open **Dashboards → vLLM → vLLM Overview**. Send some traffic (see [Load Testing](#load-testing)) and the panels will start moving within seconds.

### Endpoints

| Service | URL |
|---|---|
| vLLM (OpenAI-compatible API) | http://localhost:8000 |
| vLLM metrics | http://localhost:8000/metrics |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

## Configuration

## Dashboard Panels

| Row | Panels |
|---|---|
| **health** | Checks prmetheus and deployment health |
| **inference** | TTFT p50/p95/p99, inter-token latency p50/p95/p99, end-to-end latency p50/p95/p99 |
| **scheduling** | Running requests, waiting requests, queue time p95, preemptions/sec |
| **throughput** |  Average output throughput, average request throughput |
| **utilization** | KV-cache utilization, prefix-cache hit rate |

## Key Metrics and Queries

> **Note:** Metric names vary across vLLM versions. For example, `vllm:gpu_cache_usage_perc` was renamed `vllm:kv_cache_usage_perc` in newer releases, and inter-token latency appears as `vllm:time_per_output_token_seconds` or `vllm:inter_token_latency_seconds` depending on version. Check `curl localhost:8000/metrics` and adjust queries to match what your build exposes.

| Metric | Type | Description |
|---|---|---|
| `vllm:time_to_first_token_seconds_bucket` | histogram | Time taken for first token p95, p90 |
| `vllm:request_time_per_output_token_seconds_bucket` | histogram | Time per output token p95, p90 |
| `vllm:kv_cache_usage_perc` | gauge | KV-cache utilization (0–100%) |
| `vllm:inter_token_latency_seconds_count` | counter | Inter tken latency(ITL) Average, p95, p90 |
| `vllm:e2e_request_latency_seconds_bucket` | histogram | E2E request latency, Average, p95, p90 |
| `vllm:engine_sleep_state` | gauge | Engine sleep state |
| `vllm:admission_rejections_total` | counter | No of admissions rejected for any reason |
| `vllm:request_prefill_time_seconds_bucket` | histogram | Time spent in prefill stage, Average, p95, p90 |
| `vllm:request_decode_time_seconds_bucket` | histogram | Time spent in decode stage, Average, p95, p90 | 
| 

## Troubleshooting

| Symptom | Likely cause and fix |
|---|---|
| Prometheus target `vllm` is DOWN | Container not ready or wrong port. Check `docker compose logs vllm` and `curl localhost:8000/metrics`. |
| Panels show "No data" | Metric name differs by vLLM version. Compare against `/metrics` output and update the queries. |
| Histogram panels are empty | No traffic yet. Histograms only populate after requests complete. |
| vLLM can't see the GPU | Verify NVIDIA Container Toolkit with `docker run --rm --gpus all nvidia/cuda:12.4.1-base-ubuntu22.04 nvidia-smi`. |
| Grafana dashboard missing | Confirm volume mounts and check `docker compose logs grafana` for provisioning errors. |
| Latency quantiles look jagged | Use a longer `rate()` window (e.g., `[5m]`) or lower request-rate noise. |

## Contributing

Pull requests are welcome. For dashboard changes, please include the exported JSON and a screenshot. For new alerts, include the rationale and a suggested threshold.

## License

Released under the [MIT License](LICENSE).