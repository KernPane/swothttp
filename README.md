# SwotHTTP

**A low-interaction HTTP honeypot in Rust with a Python analysis pipeline.**

SwotHTTP pretends to be a vulnerable web server. It serves fake login pages and
simulated configuration files, records every request it receives, and then
analyzes the captured traffic to flag suspicious activity and assess risk by
source IP.

The project is split in two halves that communicate through a simple,
inspectable file format:

- **Rust core** — the trap. Accepts TCP connections, parses HTTP requests,
  serves static decoy responses, and appends one JSON event per request to
  `data/events.jsonl`.
- **Python analyzer** — the brain. Reads the event log, validates every
  record, detects requests to monitored paths, escalates risk for repeated
  attempts, and prints a summary report.

> **Status:** V1 prototype. Capture, validation, detection, in-memory risk
> assessment, reporting, and unit tests on both sides are implemented. The
> analyzer processes the available records once per run; it does not follow
> the file continuously yet.

---

## Table of Contents

- [How It Works](#how-it-works)
- [The Rust Core](#the-rust-core)
- [The Python Analyzer](#the-python-analyzer)
- [Event Format](#event-format)
- [Requirements](#requirements)
- [Quick Start](#quick-start)
- [Manual Setup and Usage](#manual-setup-and-usage)
- [Example Report](#example-report)
- [Running the Tests](#running-the-tests)
- [Project Structure](#project-structure)
- [Current Limitations](#current-limitations)
- [Security and Responsible Use](#security-and-responsible-use)
- [Roadmap](#roadmap)
- [Contributors](#contributors)
- [License](#license)

---

## How It Works

1. The Rust core listens on `0.0.0.0:8080` and handles each connection in its
   own thread, with a read timeout so idle clients cannot hold the server.
2. Every request is parsed into method, path, headers, and body, then written
   as a single JSON line to `data/events.jsonl` with a UTC timestamp, the
   client IP, and the User-Agent.
3. The response is a decoy chosen by path: a fake admin login, a fake
   WordPress login, a simulated `.env` file with canary credentials, a
   simulated `.git/config`, or a plain Apache-style 404 for everything else.
   Responses impersonate an old Apache/PHP stack to look like a soft target.
4. The Python analyzer reads the JSONL log, validates each event against a
   strict schema (invalid records are skipped, never crash the run), and
   matches paths against detection rules. Query strings do not evade
   detection.
5. Risk is assessed per source IP and rule: repeated attempts escalate the
   level, and the final level never drops below the rule's base severity.
6. A text report summarizes totals, methods, detections by risk and rule, the
   most active suspicious IPs, the most targeted paths, and recent
   detections. Request bodies are deliberately excluded from reports.

## The Rust Core

Located in `core/`, written in Rust (2024 edition) using only `std` plus
`serde`/`serde_json` for event serialization and `chrono` for timestamps.

| Module | Responsibility |
| --- | --- |
| `src/main.rs` | Entry point: binds the listener and starts serving |
| `src/server.rs` | TCP listener, thread-per-connection handling, read timeout |
| `src/http.rs` | Minimal HTTP request parser (method, path, headers, body) |
| `src/decoys.rs` | Static decoy responses selected by request path |
| `src/logger.rs` | Event struct and JSONL append-only logging |

Decoy responses by path:

| Path | Simulated response |
| --- | --- |
| `/admin` | Fake administrative login page |
| `/wp-login.php` | Fake WordPress login page |
| `/.env` | Simulated environment file with canary credentials |
| `/.git/config` | Simulated Git configuration |
| Any other path | Apache-style `404 Not Found` |

These are static simulations. No real files are exposed and no submitted
input is ever executed.

## The Python Analyzer

Located in `analyzer/`, written in Python with `pydantic` for validation and
`pytest` for tests.

| Module | Responsibility |
| --- | --- |
| `src/main.py` | Entry point: wires reader, pipeline, detector, and reporter |
| `src/reader/` | Incremental JSONL reader and event-file path resolution |
| `src/models/` | `Event` and `DetectionResult` schemas (Pydantic) |
| `src/pipeline/` | Validation pipeline; skips malformed records safely |
| `src/detection/rules.py` | Monitored paths and their base severities |
| `src/detection/detector.py` | Matches events against the rules |
| `src/detection/risk_assessment.py` | Per-IP escalation for repeated attempts |
| `src/reporting/reporter.py` | Human-readable summary report |

Detection rules:

| Rule | Path | Base severity |
| --- | --- | --- |
| `admin_panel_access` | `/admin` | Medium |
| `env_file_access` | `/.env` | High |
| `sensitive_file_access` | `/etc/passwd` | Critical |
| `wordpress_login_access` | `/wp-login.php` | High |

Risk escalation, counted per source IP and rule within a run:

| Attempts | Minimum risk level |
| --- | --- |
| 1 | Rule's base severity |
| 2 | Medium |
| 3–4 | High |
| 5 or more | Critical |

The final level is the higher of the base severity and the escalation level.
Counts live in memory and reset when the analyzer exits.

## Event Format

One JSON object per line in `data/events.jsonl`. The file and its parent
directory are created automatically when the first event is logged.

```json
{"timestamp":"2026-12-19T18:10:00Z","ip":"192.168.1.50","port":8080,"method":"POST","path":"/admin","user_agent":"Mozilla/5.0","body":""}
```

| Field | Type | Meaning |
| --- | --- | --- |
| `timestamp` | string | Event time in UTC (RFC 3339, timezone required) |
| `ip` | string | Remote client IP address |
| `port` | integer | Local honeypot port |
| `method` | string | HTTP method |
| `path` | string | Request target, including query string if present |
| `user_agent` | string | Client User-Agent; may be absent in input |
| `body` | string | Captured request body; analyzer accepts up to 4096 UTF-8 bytes |

Missing bodies are treated as empty strings. Captured data is
attacker-controlled and may contain sensitive content — protect the event
file accordingly.

## Requirements

- **Rust** stable with 2024 edition support (via [rustup](https://rustup.rs))
- **Python 3.10+**
- `curl` (only for the manual test requests below)

Python dependencies (`pydantic`, `pytest`) are listed in
`analyzer/requirements.txt`. Rust dependencies are managed by Cargo through
`core/Cargo.toml`.

## Quick Start

Clone the repository and run the bundled test script from the root:

```sh
git clone https://github.com/KernPane/swothttp.git
cd swothttp
./swt
```

The `swt` script does everything in one command: creates the Python virtual
environment if needed, installs dependencies, starts the honeypot, sends test
requests to the decoy paths, runs the analyzer, prints the report, and shuts
the honeypot down.

To call it as a plain `swt` command from anywhere:

```sh
chmod +x swt
sudo ln -s "$PWD/swt" /usr/local/bin/swt
```

## Manual Setup and Usage

Prefer to run each half yourself? From the repository root:

**1. Set up the analyzer environment**

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r analyzer/requirements.txt
```

**2. Start the honeypot** (first terminal)

```sh
cargo run --manifest-path core/Cargo.toml
```

It binds to all network interfaces on port `8080`.

**3. Generate test traffic** (second terminal)

```sh
curl http://127.0.0.1:8080/admin
curl http://127.0.0.1:8080/.env
curl http://127.0.0.1:8080/wp-login.php
curl -X POST http://127.0.0.1:8080/admin -d "user=admin&pass=1234"
curl http://127.0.0.1:8080/
```

**4. Run the analyzer**

```sh
python analyzer/src/main.py
```

The analyzer reads the complete records currently in `data/events.jsonl` and
prints the report. Run it again at any time to report the file's current
contents.

## Example Report

```text
SwotHTTP honeypot activity report
==================================
Events processed: 5
Unique source IPs: 1
Suspicious detections: 4
Unique suspicious IPs: 1
HTTP methods: GET: 4, POST: 1

Risk distribution:
  Low: 0
  Medium: 2
  High: 2
  Critical: 0

Detection rules:
  admin_panel_access: 2 detection(s)
  env_file_access: 1 detection(s)
  wordpress_login_access: 1 detection(s)

Most active suspicious IPs:
  127.0.0.1: 4 detection(s)

Most targeted monitored paths:
  '/admin': 2 detection(s)
  '/.env': 1 detection(s)
  '/wp-login.php': 1 detection(s)

Recent detections (up to 10):
  2026-12-29T21:17:00+00:00 | MEDIUM | 127.0.0.1 | GET '/admin' | rule=admin_panel_access | attempts=1
  2026-12-29T21:17:00+00:00 | HIGH | 127.0.0.1 | GET '/.env' | rule=env_file_access | attempts=1
  2026-12-29T21:17:00+00:00 | HIGH | 127.0.0.1 | GET '/wp-login.php' | rule=wordpress_login_access | attempts=1
  2026-12-29T21:17:00+00:00 | MEDIUM | 127.0.0.1 | POST '/admin' | rule=admin_panel_access | attempts=2
```

## Running the Tests

Python analyzer (98 tests):

```sh
python -m pytest analyzer/test -v
```

Rust core:

```sh
cargo test --manifest-path core/Cargo.toml
```

## Project Structure

```text
swothttp/
├── swt                      # One-command local test script
├── core/                    # Rust honeypot
│   ├── Cargo.toml
│   ├── src/
│   │   ├── main.rs
│   │   ├── server.rs        # Listener + thread per connection
│   │   ├── http.rs          # Request parser
│   │   ├── decoys.rs        # Fake responses by path
│   │   └── logger.rs        # JSONL event logging
│   └── tests/               # Integration tests per module
├── analyzer/                # Python analysis pipeline
│   ├── requirements.txt
│   ├── src/
│   │   ├── main.py
│   │   ├── reader/          # JSONL reading
│   │   ├── models/          # Event / detection schemas
│   │   ├── pipeline/        # Validation pipeline
│   │   ├── detection/       # Rules, detector, risk assessment
│   │   └── reporting/       # Summary report
│   └── test/unit/           # Unit tests per module
└── data/                    # Created at runtime
    └── events.jsonl         # Captured events (not versioned)
```

## Current Limitations

- HTTP parsing is intentionally minimal: a single bounded read per
  connection, no chunked transfer encoding, no keep-alive, no HTTPS/TLS.
- The analyzer is a one-shot report, not a continuous file follower, and
  risk counts reset between runs.
- Detection rules are fixed in code; there is no configuration file yet.
- No dashboard, alerting, persistent storage, or threat-intelligence
  integration.
- The server binds to `0.0.0.0:8080`. Do not expose this prototype to
  untrusted networks without isolation.

## Security and Responsible Use

SwotHTTP is a defensive research and learning tool. Run it only on systems
and networks you own or are explicitly authorized to monitor, preferably in
an isolated environment (a dedicated VM or container). Captured events may
contain attacker-supplied or sensitive data: restrict access to
`data/events.jsonl`, never commit it, and never put real credentials in decoy
responses — the bundled secrets are canaries, meant to be recognized if they
ever show up elsewhere.

## Roadmap

- [ ] Continuous analysis mode (follow the JSONL file as events arrive)
- [ ] Configurable detection rules and bind address/port
- [ ] More convincing, differentiated decoy pages per path
- [ ] Persistent risk state across analyzer runs
- [ ] Real-time alerts (e.g. Telegram/Discord bot)
- [ ] Connection limits and hardened request reading in the core

## Contributors

- **Mateus** ([@mrtxdev](https://github.com/mrtxdev)) — Rust core: TCP server,
  HTTP parser, decoy responses, and event logging.
- **Rubens Golfetto** ([@gftcode](https://github.com/gftcode)) — Python
  analyzer: event validation, detection rules, risk assessment, and
  reporting.

## License

MIT. See [LICENSE](LICENSE).
