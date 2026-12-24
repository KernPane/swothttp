use core::http::Request;

#[test]
fn test_parse_valid_get_request() {
    let raw = "GET /admin HTTP/1.1\r\nHost: localhost:8080\r\nUser-Agent: curl/8.0\r\n\r\n";
    let req = Request::parse(raw).unwrap();

    assert_eq!(req.method, "GET");
    assert_eq!(req.path, "/admin");
    assert_eq!(
        req.headers,
        vec![("Host", "localhost:8080"), ("User-Agent", "curl/8.0")]
    );
    assert_eq!(req.body, "");
}

#[test]
fn test_parse_valid_post_with_body() {
    let raw = "POST /wp-login.php HTTP/1.1\r\nHost: target.local\r\nContent-Length: 23\r\n\r\nuser=admin&pass=123456";
    let req = Request::parse(raw).unwrap();

    assert_eq!(req.method, "POST");
    assert_eq!(req.path, "/wp-login.php");
    assert_eq!(
        req.headers,
        vec![("Host", "target.local"), ("Content-Length", "23")]
    );
    assert_eq!(req.body, "user=admin&pass=123456");
}

#[test]
fn test_parse_malformed_requests() {
    assert!(Request::parse("").is_err());
    assert!(Request::parse("lixo aleatorio sem delimitador").is_err());
    assert!(Request::parse("\r\n\r\n").is_err());
    assert!(Request::parse("GET\r\n\r\n").is_err());
}
