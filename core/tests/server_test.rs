use std::net::{TcpListener, TcpStream};
use std::thread;
use std::time::Duration;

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
            Err(error) => println!("{}", error),
        }
    }
}

pub fn serve_client(mut stream: TcpStream) {
    let _ = stream.set_read_timeout(Some(Duration::from_secs(5)));

    if let Ok(ip) = stream.peer_addr() {
        println!("connection IP: {}", ip);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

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

        let _client = TcpStream::connect(addr).unwrap();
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
            let client = TcpStream::connect(addr);
            assert!(client.is_ok());
        }

        thread::sleep(Duration::from_millis(50));
    }
}
