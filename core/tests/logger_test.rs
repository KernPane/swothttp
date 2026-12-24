
use core::http::Request;
use core::logger::AttackEvent;
use std::fs;
use std::path::PathBuf;

fn temp_log_path(test_name: &str) -> PathBuf {
    std::env::temp_dir().join(format!(
        "swothttp_{}_{}.jsonl",
        test_name,
        std::process::id()
    ))
}

#[test]
fn test_log_attack_writes_valid_jsonl() {
    let path = temp_log_path("valid");
    let path_str = path.to_str().unwrap();
    let _ = fs::remove_file(&path);

    let req = Request {
        method: "POST",
        path: "/wp-login.php",
        headers: vec![("User-Agent", "Mozilla/5.0 (Hydra)")],
        body: "log=admin&pwd=123456",
    };

    AttackEvent::log_attack("192.168.1.50", 8080, path_str, &req).unwrap();

    let content = fs::read_to_string(&path).unwrap();
    let event: AttackEvent = serde_json::from_str(content.trim()).unwrap();

    assert_eq!(event.ip, "192.168.1.50");
    assert_eq!(event.port, 8080);
    assert_eq!(event.method, "POST");
    assert_eq!(event.path, "/wp-login.php");
    assert_eq!(event.user_agent, "Mozilla/5.0 (Hydra)");
    assert_eq!(event.body, "log=admin&pwd=123456");
    assert!(event.timestamp.ends_with('Z'));

    let _ = fs::remove_file(&path);
}

#[test]
fn test_log_attack_appends_multiple_lines_and_defaults_user_agent() {
    let path = temp_log_path("append");
    let path_str = path.to_str().unwrap();
    let _ = fs::remove_file(&path);

    let req1 = Request {
        method: "GET",
        path: "/.env",
        headers: vec![],
        body: "",
    };

    let req2 = Request {
        method: "GET",
        path: "/admin",
        headers: vec![("user-agent", "curl/8.0")],
        body: "",
    };

    AttackEvent::log_attack("10.0.0.5", 8080, path_str, &req1).unwrap();
    AttackEvent::log_attack("10.0.0.6", 8080, path_str, &req2).unwrap();

    let content = fs::read_to_string(&path).unwrap();
    let lines: Vec<&str> = content.lines().collect();
    assert_eq!(lines.len(), 2);

    let event1: AttackEvent = serde_json::from_str(lines[0]).unwrap();
    let event2: AttackEvent = serde_json::from_str(lines[1]).unwrap();

    assert_eq!(event1.user_agent, "unknown");
    assert_eq!(event2.user_agent, "curl/8.0");

    let _ = fs::remove_file(&path);
}
