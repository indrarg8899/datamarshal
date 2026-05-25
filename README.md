# DataMarshal

Multi-agent self-healing ETL orchestrator, powered by Xiaomi MiMo V2.5 Pro.

## What It Solves

Production ETL pipelines fail silently. Schema drifts, an upstream API throttles, a vendor renames a column, and the pipeline starts emitting NULLs that downstream BI treats as zeros. Operators learn about it 3 days later from a finance team complaint. Existing tools (Airflow, Dagster) report failure but cannot diagnose root cause. DataMarshal replaces the on-call engineer with 5 agents that detect, diagnose, and auto-heal common failure modes; MiMo provides the reasoning that maps a vague error stack to a specific fix proposal.

## Architecture

```
┌──────────┐  ┌──────────┐  ┌──────────────┐  ┌──────────┐  ┌──────────┐
│  Watchdog│→ │  Diagnose│→ │ MiMo Reasoner│→ │  Patcher │→ │  Escalato│
│          │  │          │  │ (long-chain) │  │          │  │          │
└──────────┘  └──────────┘  └──────────────┘  └──────────┘  └──────────┘
     │             │                │               │             │
     └─────────────┴────────────────┴───────────────┴─────────────┘
                        shared event bus
```

### Agent Roles

| Agent | Job | Model |
|-------|-----|-------|
| Watchdog | Monitor every pipeline run, capture exit code, runtime, row counts, schema hash | rule-based |
| Diagnoser | Compare current run against rolling baseline, fingerprint anomaly type (volume drop, schema drift, latency spike, null surge) | statistical |
| MiMo Reasoner | Long-chain reasoning over fingerprint + log tail + recent commits, propose root cause + remediation patch | **MiMo V2.5 Pro** |
| Patcher | Apply safe auto-fixes (retry with backoff, schema migration, column alias) inside a sandbox before production | deterministic |
| Escalator | Page the on-call engineer via PagerDuty when auto-heal fails or risk score exceeds threshold | deterministic |

## Why MiMo

The Reasoner agent runs **long-chain CoT** for every event. Concretely:

1. **Failure-class identification** — map a Python traceback or SQL error to one of 12 known failure classes
2. **Causal chain** — reason backward from the symptom to the most-likely upstream change (vendor API, deploy, schema migration)
3. **Counter-evidence search** — verify the proposed cause against recent monitoring data before approving auto-heal
4. **Patch synthesis** — generate a minimal, reversible patch tied to the failure class

MiMo handles the reasoning chain end-to-end in a single inference pass.

## Stack

- Python 3.12, asyncio
- Airflow / Dagster integration via REST
- Xiaomi MiMo V2.5 Pro via OpenAI-compatible endpoint
- PostgreSQL for run history, Sentry for error capture
- Kubernetes deployment

## Status

- ✅ Core pipeline: production
- 🟡 MiMo Reasoner: integrated, A/B testing against rule-based baseline
- 🔜 Public dashboard: pending validation suite

## Quick Start

```bash
git clone https://github.com/indrarg8899/datamarshal
cd datamarshal
pip install -r requirements.txt
cp .env.example .env  # add MIMO_API_KEY and provider keys
python -m datamarshal.run --mode watch
```

## License

MIT
