use std::net::{TcpListener, TcpStream};

pub fn open_port(addr: &str) -> std::io::Result<TcpListener> {
    let listener = TcpListener::bind(addr)?;
    Ok(listener)
}

// TODO: finnaly the function.
pub fn serve(addr: &str) -> std::io::Result<()> {
    let mut stream = TcpStream::connect(addr)?;
    Ok(())
}
