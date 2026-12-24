use core::decoys::generate_response;
use core::http::Request;

#[test]
fn test_decoy_admin_and_wp_login() {
    let raw_admin = "GET /admin HTTP/1.1\r\nHost: localhost\r\n\r\n";
    let req_admin = Request::parse(raw_admin).unwrap();
    let res_admin = generate_response(&req_admin);

    assert!(res_admin.starts_with("HTTP/1.1 200 OK\r\n"));
    assert!(res_admin.contains("Server: Apache/2.4.49 (Unix) PHP/7.4.3"));
    assert!(res_admin.contains("Content-Type: text/html"));
    assert!(res_admin.contains("<form method=\"POST\">"));

    let raw_wp = "GET /wp-login.php HTTP/1.1\r\nHost: localhost\r\n\r\n";
    let req_wp = Request::parse(raw_wp).unwrap();
    let res_wp = generate_response(&req_wp);

    assert!(res_wp.starts_with("HTTP/1.1 200 OK\r\n"));
    assert!(res_wp.contains("Admin Login"));
}

#[test]
fn test_decoy_env_and_git_config() {
    let raw_env = "GET /.env HTTP/1.1\r\nHost: localhost\r\n\r\n";
    let req_env = Request::parse(raw_env).unwrap();
    let res_env = generate_response(&req_env);

    assert!(res_env.starts_with("HTTP/1.1 200 OK\r\n"));
    assert!(res_env.contains("Content-Type: text/plain"));
    assert!(res_env.contains("AWS_SECRET_ACCESS_KEY="));

    let raw_git = "GET /.git/config HTTP/1.1\r\nHost: localhost\r\n\r\n";
    let req_git = Request::parse(raw_git).unwrap();
    let res_git = generate_response(&req_git);

    assert!(res_git.starts_with("HTTP/1.1 200 OK\r\n"));
    assert!(res_git.contains("[remote \"origin\"]"));
}

#[test]
fn test_decoy_not_found() {
    let raw_404 = "GET /rota-inexistente HTTP/1.1\r\nHost: localhost\r\n\r\n";
    let req_404 = Request::parse(raw_404).unwrap();
    let res_404 = generate_response(&req_404);

    assert!(res_404.starts_with("HTTP/1.1 404 Not Found\r\n"));
    assert!(res_404.contains("Server: Apache/2.4.49 (Unix) PHP/7.4.3"));
    assert!(res_404.contains("404 Not Found"));
}
