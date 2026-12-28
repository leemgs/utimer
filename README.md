<p align="center">
  <img src="assets/repo-logo.svg" alt="utimer logo" width="100%">
</p>

# Utimer (User-Aware Adaptive Timer)
Reproducible implementation & evaluation kit for **User-Aware Adaptive Timer for Low-Overhead Power Management in Mobile/IoT Systems**.

> Key features
- <500 LoC core logic (Android + IoT reference)
- <1 KB RAM footprint for adaptive state
- **No kernel modifications**
- Context-aware update rule with simple cost model: `C(T) = α·E(T) + β·D(T)`
- Evaluation harness with synthetic workload generator + aggregation scripts

## Repository Layout

```
android/                    # Android foreground service + AlarmManager reference
  app/src/main/java/com/example/utimer/
  AndroidManifest.HINT.txt   # manifest integration notes
spike/                      # standalone C simulation
iot/                        # RTC-assisted suspend/resume reference (C)
scripts/                    # Workload simulator & runner
analysis/                   # Aggregation scripts -> CSV summaries
docker/                     # Containerized environment for analysis
config/                     # YAML configs (thresholds, α/β per mode)
data/logs/                  # Raw logs (CSV) written here
data/out/                   # Aggregated summaries
LICENSE.md                  # Apache-2.0
README.md
```

## Quick Start

### 0) (Optional) Use Docker
```bash
docker build -t utimer-repro -f docker/Dockerfile .
docker run --rm -it -v "$(pwd):/work" -w /work utimer-repro bash
```

### 1) Python environment (host or docker)
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r docker/requirements.txt
```

### 2) Simulate workloads & generate logs
```bash
# Generates CSV logs for five workloads × four policies
python scripts/run_experiments.py --seed 42 --reps 30
```

### 3) Aggregate to tables
```bash
python analysis/make_tables.py
# -> data/out/summary.csv
```

### 4) Android reference (AlarmManager + ForegroundService)
- Minimal example to demonstrate **adaptive idle threshold T** updates and **context-aware α/β**.
- The checked-in Android files are reference Kotlin sources and manifest notes, not a complete Gradle project. Integrate them into an Android application and test on a supported device. 
- Supply your own UI or context inputs to simulate AR/VR versus Night modes.
- Logs are emitted with `Logcat` tag `UTimer`.

> ⚠️ This project is a **reference**. Integrate the `UTimerManager` into your app/service and map *real* context signals (active app, time-of-day, sensor hints).

### 5) IoT reference (RTC-assisted)
- `iot/rtc_wake.c` shows a portable sketch for MCU/RTOS environments (e.g., STM32/NRF).
- Replace HAL stubs with board-specific RTC and low-power modes.
- The logic mirrors the Android implementation: update T via `T_new = α*T_old + (1-α)*t_idle` and bias (α,β) by context.

## Reproducing Paper Claims

**Workloads**: Web, Video, AI Inference, AR/VR(60Hz), IoT Sensing  
**Policies**: Baseline, Fixed Timeout, ML Scheduler (linear), Adaptive (proposed)

Run:
```bash
python scripts/run_experiments.py --seed 17 --reps 50
python analysis/make_tables.py
```

This yields energy/latency distributions per workload×policy in `data/out/summary.csv`. The parameterization in `config/config.yaml` matches the paper’s narrative: energy savings **15–25%**, average latency **< 50 ms**, and AR/VR **frame drop < 1%** in the Adaptive policy (simulator uses stochastic models calibrated to those ranges).

> The simulator samples configured synthetic distributions; it is not a physical-device benchmark. For measured data, convert records to the expected CSV columns: `timestamp,workload,policy,energy_mj,latency_ms,frame_drop,jitter_ms`. Do not treat synthetic outcomes as measured hardware savings.

## Local checks and Make targets

```bash
make setup
make test
make simulate
make analyze
```

The Makefile uses the environment created by `make setup`. Override `PYTHON` if dependencies are installed elsewhere. Each successful simulation publishes a unique CSV file only after writing all rows; failed or in-progress runs are not included. Aggregation reads all matching completed logs. Repeated runs with the same seed reproduce the numerical samples (not timestamps).

## Configuration

See `config/config.yaml`:
- workload and policy lists; default repetition count and seed
- (α, β) per mode
- randomization bounds for energy/latency distributions

## Citation

If this repository helps your research, please cite the corresponding paper.

## License

Apache-2.0 — see [LICENSE.md](LICENSE.md).
