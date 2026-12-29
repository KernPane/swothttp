
class Rules:
    RULES = {
      "/admin": {
          "name": "ADMIN_PANEL_ACCESS",
          "severity": "medium"
      },
      "/.env": {
          "name": "ENV_FILE_ACCESS",
          "severity": "high"
      },
      "/etc/passwd": {
          "name": "SENSITIVE_FILE_ACCESS",
          "severity": "critical"
      },
      "/wp-login.php": {
          "name": "WORDPRESS_LOGIN_ACCESS",
          "severity": "high"
      }
    }

    def get_rule(self, path: str):
        return self.RULES.get(path)
  