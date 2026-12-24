use core::server::*;
use std::io::Write;
use std::net::TcpStream;
use std::thread;
use std::time::Duration;

#[test]
fn test_open_port() {
    let listener = open_port("127.0.0.1:0");
    assert!(listener.is_ok());

    let invalid = open_port("endereco_invalido");
    assert!(invalid.is_err());
}

#[test]
fn test_serve_client() {
    let listener = open_port("127.0.0.1:0").unwrap();
    let addr = listener.local_addr().unwrap();

    let mut client = TcpStream::connect(addr).unwrap();
    client
        .write_all(b"GET /admin HTTP/1.1\r\nHost: localhost\r\n\r\n")
        .unwrap();

    let (stream, _) = listener.accept().unwrap();
    serve_client(stream);
}

#[test]
fn test_serve_full_flow() {
    let listener = open_port("127.0.0.1:0").unwrap();
    let addr = listener.local_addr().unwrap();

    thread::spawn(move || {
        serve(listener);
    });

    for _ in 0..3 {
        let mut client = TcpStream::connect(addr).unwrap();
        client.write_all(b"GET / HTTP/1.1\r\n\r\n").unwrap();
    }

    thread::sleep(Duration::from_millis(50));
}
