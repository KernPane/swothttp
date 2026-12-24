use crate::http::Request;

pub fn generate_response(req: &Request) -> String {
    let (status, content_type, body) = match req.path {
        "/wp-login.php" | "/admin" => (
            "200 OK",
            "text/html",
            "<html><body><h1>Admin Login</h1><form method=\"POST\"><input name=\"user\"/><input type=\"password\" name=\"pass\"/><button type=\"submit\">Login</button></form></body></html>",
        ),
        "/.env" => (
            "200 OK",
            "text/plain",
            "APP_ENV=production\nDB_HOST=10.0.0.12\nDB_USER=root\nDB_PASS=canary_secret_9912\nAWS_SECRET_ACCESS_KEY=AKIAIOSFODNN7CANARY",
        ),
        "/.git/config" => (
            "200 OK",
            "text/plain",
            "[core]\n\trepositoryformatversion = 0\n\tbare = false\n[remote \"origin\"]\n\turl = https://internal.local",
        ),
        _ => (
            "404 Not Found",
            "text/html",
            "<html><body><h1>404 Not Found</h1><p>Apache/2.4.49 (Unix) Server</p></body></html>",
        ),
    };

    format!(
        "HTTP/1.1 {}\r\nServer: Apache/2.4.49 (Unix) PHP/7.4.3\r\nContent-Type: {}\r\nContent-Length: {}\r\nConnection: close\r\n\r\n{}",
        status,
        content_type,
        body.len(),
        body
    )
}
