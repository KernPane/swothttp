use crate::http::Request;
use serde::{Deserialize, Serialize};
use std::fs::{OpenOptions, create_dir_all};
use std::io::{self, Write};
use std::path::Path;

#[derive(Debug, Serialize, Deserialize)]
pub struct AttackEvent {
    pub timestamp: String,
    pub ip: String,
    pub port: u16,
    pub method: String,
    pub path: String,
    pub user_agent: String,
    pub body: String,
}

impl AttackEvent {
    pub fn log_attack(ip: &str, port: u16, file_path: &str, req: &Request) -> io::Result<()> {
        let timestamp = chrono::Utc::now().to_rfc3339_opts(chrono::SecondsFormat::Secs, true);

        let user_agent = req
            .headers
            .iter()
            .find(|(key, _)| key.eq_ignore_ascii_case("user-agent"))
            .map(|(_, value)| value.to_string())
            .unwrap_or_else(|| "unknown".to_string());

        let attack_event = AttackEvent {
            timestamp,
            ip: ip.to_string(),
            port,
            method: req.method.to_string(),
            path: req.path.to_string(),
            user_agent,
            body: req.body.to_string(),
        };

        if let Some(dir) = Path::new(file_path).parent() {
            create_dir_all(dir)?;
        }

        let mut file = OpenOptions::new()
            .create(true)
            .append(true)
            .open(file_path)?;

        let json_line = serde_json::to_string(&attack_event).map_err(io::Error::other)?;

        writeln!(file, "{}", json_line)?;

        Ok(())
    }
}
