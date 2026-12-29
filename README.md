# SwotHTTP

SwotHTTP is a low-interaction TCP/HTTP honeypot with a Python event-analysis pipeline. The Rust core accepts HTTP connections, serves static decoy responses, and appends request events to JSON Lines (JSONL). The analyzer validates those events, detects requests to monitored paths, assesses repeated activity, and prints a text report.

> **Status:** V1 prototype. Capture, event validation, path detection, in-memory risk assessment, reporting, and unit tests are implemented. The analyzer processes the available JSONL records once; it does not follow the file continuously.

## What it does

```text
HTTP request -> Rust core -> decoy response + data/events.jsonl
                                  |
                                  v
JSONL reader -> event validation -> detection -> risk assessment -> report
```

### Rust core

Located in `core/`. It listens on `0.0.0.0:8080`, parses a request, returns a static response, and logs the event to `data/events.jsonl`.

| Path | Simulated response |
| --- | --- |
| `/admin` | Fake administrative login page |
| `/wp-login.php` | Fake WordPress login page |
| `/.env` | Simulated environment configuration |
| `/.git/config` | Simulated Git configuration |
| Other paths | HTTP 404 response |

These are static decoys; they do not expose real system files or execute submitted commands.

### Python analyzer

Located in `analyzer/`. The reader processes complete, newline-terminated JSONL records. The pipeline validates event fields and skips invalid records. The detector currently matches these paths; query strings do not prevent a match.

| Rule | Path | Base severity |
| --- | --- | --- |
| `admin_panel_access` | `/admin` | Medium |
| `env_file_access` | `/.env` | High |
| `sensitive_file_access` | `/etc/passwd` | Critical |
| `wordpress_login_access` | `/wp-login.php` | High |

Risk assessment counts detections by source IP and rule. Repeated attempts raise the risk level to at least Medium at 2 attempts, High at 3–4, and Critical at 5 or more. The final level never goes below the rule's base severity. Counts are in memory and reset when the analyzer exits.

The reporter prints processed-event and source-IP totals, HTTP methods, detections by risk and rule, the most active suspicious IPs, the most targeted paths, and up to 10 recent detections. Request bodies are deliberately excluded from reports.

## Event format

The Rust core writes one JSON object per line to `data/events.jsonl`. The file and its parent directory are created when the first event is logged.

```json
{"timestamp":"2026-12-19T18:10:00Z","ip":"192.168.1.50","port":8080,"method":"POST","path":"/admin","user_agent":"Mozilla/5.0","body":""}
```

| Field | Type | Meaning |
| --- | --- | --- |
| `timestamp` | String | Time of the event; must include a timezone |
| `ip` | String | Remote client IP address |
| `port` | Integer | Local honeypot port |
| `method` | String | HTTP method |
| `path` | String | Request target |
| `user_agent` | String | Client User-Agent; may be absent in input |
| `body` | String | Captured request body; analyzer limit is 4096 UTF-8 bytes |

Missing bodies are treated as empty strings. Captured request data may contain sensitive or attacker-controlled content; protect the event file and avoid collecting real credentials.

## Requirements

- Python 3.10 or newer
- Rust stable with Rust 2024 edition support

Python's third-party dependencies, including the test runner, are listed in `analyzer/requirements.txt`. Rust dependencies are managed separately in `core/Cargo.toml`.

## Setup

From the repository root:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r analyzer/requirements.txt
```

Build the Rust core:

```sh
cargo build --manifest-path core/Cargo.toml
```

## Run

Start the honeypot in one terminal:

```sh
cargo run --manifest-path core/Cargo.toml
```

It binds to all network interfaces on port `8080`. In another terminal, generate a few local test requests:

```sh
curl http://127.0.0.1:8080/admin
curl http://127.0.0.1:8080/.env
curl http://127.0.0.1:8080/wp-login.php
curl http://127.0.0.1:8080/
```

Run the analyzer from the repository root:

```sh
python analyzer/src/main.py
```

The analyzer reads the complete records currently available in `data/events.jsonl` and prints a summary. Run it again to report the file's current contents.

## Tests

Run the Python tests:

```sh
python -m pytest analyzer/test -v
```

Run the Rust tests:

```sh
cargo test --manifest-path core/Cargo.toml
```

## Current limitations

- HTTP parsing uses a single bounded read per connection and is not a full HTTP implementation.
- No HTTPS/TLS, persistent risk storage, risk time window, configurable rules, dashboard, or external threat-intelligence integration.
- The analyzer is a one-shot report, not a continuous file follower.
- The server binds to `0.0.0.0`; do not expose this prototype to untrusted networks.

## Security

Use SwotHTTP only on systems and networks you own or are authorized to monitor. Test in an isolated environment, restrict access to captured events, and treat request data as untrusted and potentially sensitive. The decoy responses are for simulation and must not contain real credentials or secrets.

## License

MIT. See [LICENSE](LICENSE).
