use std::time::Duration;
use std::{
    io::Read,
    net::{TcpListener, TcpStream},
    thread,
};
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
    let mut buffer = [0u8; 4096];
    let _ = stream.set_read_timeout(Some(Duration::from_secs(5)));

    if let Ok(ip) = stream.peer_addr() {
        println!("connection IP: {}", ip);
    }

    let bytes_read = stream.read(&mut buffer).unwrap_or_else(|err| {
        eprint!("{err}");
        0
    });
    if bytes_read == 0 {
        return;
    }
    let buffer_to_string = String::from_utf8_lossy(&buffer[0..bytes_read]);
    println!("{}", buffer_to_string);
}
