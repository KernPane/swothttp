use core::server::{open_port, serve};
use std::io;

fn main() -> io::Result<()> {
    let addr = "0.0.0.0:8080";
    let listener = open_port(addr)?;
    println!("SwotHTTP honeypot listening on {}", addr);

    serve(listener);
    Ok(())
}
