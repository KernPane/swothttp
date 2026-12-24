#[derive(Debug, PartialEq)]
pub struct Request<'a> {
    pub method: &'a str,
    pub path: &'a str,
    pub headers: Vec<(&'a str, &'a str)>,
    pub body: &'a str,
}

impl<'a> Request<'a> {
    pub fn parse(raw: &'a str) -> Result<Request<'a>, &'static str> {
        let (head, body) = raw
            .split_once("\r\n\r\n")
            .ok_or("Malformed HTTP request: missing header terminator")?;
        let mut lines = head.lines();
        let request_line = lines.next().ok_or("Empty HTTP request")?;
        let mut request_parts = request_line.split_whitespace();
        let method = request_parts.next().ok_or("Missing HTTP method")?;
        let path = request_parts.next().ok_or("Missing HTTP path")?;
        let mut headers: Vec<(&str, &str)> = Vec::new();

        for line in lines {
            if let Some((key, value)) = line.split_once(":") {
                headers.push((key.trim(), value.trim()));
            }
        }
        Ok(Request {
            method,
            path,
            headers,
            body,
        })
    }
}
