# Vulnerable Flask Application - Security Demonstration

⚠️ **WARNING: This application contains multiple intentional security vulnerabilities for educational purposes only. DO NOT use in production!**

## Overview

This Flask application demonstrates common security vulnerabilities found in web applications. It is designed to accompany the "Software Development Security Best Practices" blog post and video series. The application contains multiple security issues that will be identified and fixed during the video walkthrough.

## Purpose

This codebase serves as a practical demonstration of:
- Common security vulnerabilities
- How vulnerabilities can be exploited
- Best practices for fixing security issues
- Real-world security testing scenarios

## Security Vulnerabilities Included

### 1. SQL Injection
- **Location**: `/api/user/<user_id>`, `/api/users/by-email`
- **Issue**: Direct string interpolation in SQL queries
- **Risk**: Attackers can manipulate database queries to access unauthorized data

### 2. No Input Validation
- **Location**: `/api/users`, `/api/search`
- **Issue**: No validation or sanitization of user input
- **Risk**: Invalid data, potential injection attacks, data integrity issues

### 3. Command Injection
- **Location**: `/api/files/<filename>`, `/api/process`
- **Issue**: User input directly executed as system commands
- **Risk**: Remote code execution, system compromise

### 4. Weak Authentication
- **Location**: `/api/login`, `/api/register`
- **Issues**: 
  - Plain text password storage
  - No rate limiting
  - Weak password requirements
  - Information disclosure
- **Risk**: Account takeover, brute force attacks

### 5. Broken Authorization
- **Location**: `/api/admin/users`, `/api/users/<user_id>`
- **Issues**:
  - Missing role-based access control
  - Users can access/modify other users' data
  - No permission checks
- **Risk**: Unauthorized access, privilege escalation

### 6. Insecure Data Handling
- **Location**: Multiple endpoints
- **Issues**:
  - Passwords exposed in API responses
  - Sensitive data logged
  - No encryption
- **Risk**: Data breaches, compliance violations

### 7. Information Disclosure
- **Location**: `/api/debug/user/<user_id>`, `/api/files/read`
- **Issues**:
  - Stack traces exposed
  - Database structure revealed
  - Path traversal vulnerabilities
- **Risk**: Information leak, system enumeration

### 8. Missing Security Headers
- **Location**: All pages
- **Issues**: No security headers configured
- **Risk**: XSS attacks, clickjacking, MIME sniffing

### 9. Hardcoded Secrets
- **Location**: `vulnerable_app.py`
- **Issues**: API keys, passwords in source code
- **Risk**: Secret exposure, unauthorized access

### 10. Insecure Session Management
- **Location**: `/api/session`
- **Issues**: No session timeout, session data exposed
- **Risk**: Session hijacking, unauthorized access

### 11. SSRF (Server-Side Request Forgery)
- **Location**: `/api/fetch`
- **Issue**: No URL validation
- **Risk**: Internal network scanning, data exfiltration

### 12. Cross-Site Scripting (XSS)
- **Location**: `/api/posts/<post_id>`
- **Issue**: No output sanitization
- **Risk**: Script injection, session theft

## Setup Instructions

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone or navigate to this directory:**
   ```bash
   cd Blog/Vlog
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   
   # On Windows:
   venv\Scripts\activate
   
   # On Linux/Mac:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application:**
   ```bash
   python vulnerable_app.py
   ```

5. **Access the application:**
   - Web interface: http://localhost:5000
   - API endpoints: http://localhost:5000/api/*

## Default Credentials

- **Admin User:**
  - Email: `admin@example.com`
  - Password: `admin123`

⚠️ **Note**: These credentials are intentionally weak for demonstration purposes.

## Testing the Vulnerabilities

### SQL Injection Example
```bash
# Try this in the admin panel or via API:
GET /api/user/1 OR 1=1
GET /api/users/by-email?email=' OR '1'='1
```

### Command Injection Example
```bash
# Try this (be careful in your environment!):
POST /api/process
{
  "filename": "test.txt; cat /etc/passwd"
}
```

### Broken Authorization Example
```bash
# Login as any user, then try to access admin endpoints:
GET /api/admin/users

# Try to delete another user:
DELETE /api/users/1
```

## Security Testing Tools

You can test this application with security scanning tools such as:
- **OWASP ZAP**: Dynamic security testing
- **Burp Suite**: Web vulnerability scanner
- **SQLMap**: SQL injection testing
- **Bandit**: Python security linter

## File Structure

```
Blog/Vlog/
├── vulnerable_app.py      # Main Flask application with vulnerabilities
├── templates/
│   ├── index.html         # Home page
│   ├── login.html         # Login page
│   └── admin.html         # Admin panel (vulnerable)
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── vulnerable_app.db     # SQLite database (created on first run)
```

## Important Notes

1. **Do NOT use this code in production** - It contains intentional security vulnerabilities
2. **Run in isolated environment** - This application is not secure
3. **Educational purposes only** - Use this to learn about security vulnerabilities
4. **Test responsibly** - Only test on your own systems

## Next Steps

1. Watch the video walkthrough to see each vulnerability explained
2. Follow along to fix each security issue
3. Implement security best practices in your own projects
4. Run security scans to verify fixes

## Resources

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [OWASP Testing Guide](https://owasp.org/www-project-web-security-testing-guide/)
- [Flask Security Best Practices](https://flask.palletsprojects.com/en/stable/security/)
- [CWE Common Weakness Enumeration](https://cwe.mitre.org/)

## License

This code is provided for educational purposes only. Use at your own risk.

---

**Remember**: Security is an ongoing process. Always stay updated with the latest security best practices and vulnerabilities.
