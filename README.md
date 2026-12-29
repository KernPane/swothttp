# Low-Interaction TCP/HTTP Honeypot

A defensive monitoring project designed to capture unsolicited TCP/HTTP activity, record it as structured events, and analyze those events for suspicious patterns. The planned implementation has two components: a Rust network core and a Python threat-analysis pipeline.

> **Status:** This repository is an early scaffold. The Rust server and Python analyzer are not yet implemented; the architecture and event format below describe the intended design, not currently available features.

## Architecture

![Low-interaction honeypot architecture](architecture.svg)

[Download the architecture diagram (SVG)](architecture.svg).

### Rust core (`core/`)

The planned network-facing component will:

- Accept TCP connections and capture the remote address.
- Use bounded reads and timeouts so slow clients do not block handling indefinitely.
- Parse HTTP requests safely and return errors for malformed input.
- Serve low-interaction decoy responses for selected paths, without providing real services or access to host data.
- Append one structured JSON event per interaction to `data/events.jsonl`.

### Python analyzer (`analyzer/`)

The planned analysis component will follow the JSONL event stream, classify activity using signatures and heuristics, optionally enrich IP addresses with threat-intelligence providers, and present reports or alerts.

## Event format

The Rust core and Python analyzer are intended to share this JSON Lines contract. Each line in `data/events.jsonl` represents one event:

```json
{
  "timestamp": "2026-12-19T18:10:00Z",
  "ip": "192.168.1.50",
  "port": 8080,
  "method": "POST",
  "path": "/wp-login.php",
  "user_agent": "Mozilla/5.0",
  "body": "{\"username\":\"example\"}"
}
```

Treat captured request data as untrusted and potentially sensitive. Protect event files, avoid storing real credentials, and define retention and access controls before collecting traffic.
The analyzer accepts request bodies up to 4096 UTF-8 bytes; omitted bodies are treated as empty.

Detection results use a required event, a lowercase `snake_case` rule ID (up to 64 characters), and one of four severities: `low`, `medium`, `high`, or `critical`. Descriptions are optional and limited to 512 characters.

The reporter summarizes processed events, HTTP methods, detection and risk-level counts, the most active suspicious IPs, the most targeted monitored paths, and up to 10 recent detections. Request bodies are deliberately excluded from the report.

## Repository layout

```text
.
├── analyzer/
│   └── src/
│       └── main.py
│       └── ...
├── core/
│   ├── Cargo.toml
│   └── src/
│       ├── lib.rs
│       └── server.rs
│       └── ...
├── architecture.svg
└── README.md
└── ...
```

## Development

The Rust crate currently has no external dependencies. To check the existing Rust scaffold:

```sh
cd core
cargo check
```

Run the analyzer and its tests from the repository root:

```sh
python3 analyzer/src/main.py
python3 -m pytest analyzer/test
```

## Safe deployment

Run a honeypot only on systems and networks you own or are explicitly authorized to monitor. Keep it isolated from sensitive systems, restrict outbound connectivity, and do not expose it to the public Internet until the server, logging, and operational safeguards have been implemented and reviewed.
