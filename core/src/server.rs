use std::time::Duration;
use std::{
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
    let _ = stream.set_read_timeout(Some(Duration::from_secs(5)));

    if let Ok(ip) = stream.peer_addr() {
        println!("connection IP: {}", ip);
    }
}
