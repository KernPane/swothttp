use crate::decoys::generate_response;
use crate::http::Request;
use crate::logger::AttackEvent;
use std::io::{Read, Write};
use std::net::{TcpListener, TcpStream};
use std::thread;
use std::time::Duration;

const EVENTS_PATH: &str = concat!(
    env!("CARGO_MANIFEST_DIR"),
    "/../analyzer/src/json/events.jsonl"
);

pub fn open_port(addr: &str) -> std::io::Result<TcpListener> {
    let listener = TcpListener::bind(addr)?;
    Ok(listener)
}

pub fn serve(listener: TcpListener) {
    for connection in listener.incoming() {
        match connection {
            Ok(stream) => {
                thread::spawn(move || serve_client(stream));
            }
            Err(error) => eprintln!("Connection error: {}", error),
        }
    }
}

pub fn serve_client(mut stream: TcpStream) {
    let mut buffer = [0u8; 4096];
    let _ = stream.set_read_timeout(Some(Duration::from_secs(5)));

    let ip = stream
        .peer_addr()
        .map(|addr| addr.ip().to_string())
        .unwrap_or_else(|_| "unknown".to_string());

    let port = stream.local_addr().map(|addr| addr.port()).unwrap_or(8080);

    let bytes_read = match stream.read(&mut buffer) {
        Ok(0) | Err(_) => return,
        Ok(n) => n,
    };

    let raw_request = String::from_utf8_lossy(&buffer[..bytes_read]);

    let req = match Request::parse(&raw_request) {
        Ok(parsed) => parsed,
        Err(_) => return,
    };

    if let Err(e) = AttackEvent::log_attack(&ip, port, EVENTS_PATH, &req) {
        eprintln!("Failed to log event: {}", e);
    }

    let response = generate_response(&req);
    let _ = stream.write_all(response.as_bytes());
    let _ = stream.flush();
}
