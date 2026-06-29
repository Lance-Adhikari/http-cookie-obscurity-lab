"""
HTTP Cookie Obscurity Lab
-------------------------
A deliberately vulnerable Flask app for learning about HTTP requests,
responses, headers, cookies, and weak session management.

IMPORTANT: This is intentionally insecure. Run locally only.
Do not copy this authentication pattern into real applications.
"""

from flask import Flask, make_response, redirect, render_template_string, request, url_for

app = Flask(__name__)

# Demo-only credentials. In real apps, never hard-code passwords.
VALID_USERNAME = "student"
VALID_PASSWORD = "ncldemo"

# Demo flag. This represents the hidden prize in a CTF-style lab.
FLAG = "FLAG{cookies_are_not_access_control}"


BASE_STYLES = """
:root {
    --bg-dark: #0f172a;
    --bg-mid: #1e293b;
    --card-bg: rgba(255, 255, 255, 0.96);
    --primary: #2563eb;
    --primary-dark: #1d4ed8;
    --success: #16a34a;
    --danger: #dc2626;
    --warning: #f59e0b;
    --text-main: #111827;
    --text-muted: #64748b;
    --border: #e5e7eb;
    --code-bg: #eef2ff;
}

* {
    box-sizing: border-box;
}

body {
    margin: 0;
    min-height: 100vh;
    font-family: "Segoe UI", Arial, sans-serif;
    color: var(--text-main);
    background:
        radial-gradient(circle at top left, rgba(37, 99, 235, 0.35), transparent 32%),
        radial-gradient(circle at bottom right, rgba(22, 163, 74, 0.22), transparent 30%),
        linear-gradient(135deg, var(--bg-dark), var(--bg-mid));
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 32px;
}

.card {
    width: 100%;
    max-width: 760px;
    background: var(--card-bg);
    border-radius: 24px;
    padding: 36px;
    box-shadow: 0 24px 80px rgba(0, 0, 0, 0.30);
    border: 1px solid rgba(255, 255, 255, 0.45);
    animation: fadeIn 0.45s ease;
}

.badge {
    display: inline-block;
    background: #dbeafe;
    color: #1e40af;
    padding: 7px 13px;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 800;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    margin-bottom: 16px;
}

h1 {
    margin: 0 0 12px;
    font-size: clamp(2rem, 5vw, 2.8rem);
    line-height: 1.1;
}

p {
    line-height: 1.65;
    color: var(--text-muted);
    font-size: 1rem;
}

label {
    display: block;
    margin-top: 18px;
    margin-bottom: 7px;
    font-weight: 700;
    color: #374151;
}

input {
    width: 100%;
    padding: 14px 15px;
    border: 1px solid var(--border);
    border-radius: 13px;
    font-size: 1rem;
    outline: none;
    background: #f8fafc;
    transition: 0.2s ease;
}

input:focus {
    border-color: var(--primary);
    background: white;
    box-shadow: 0 0 0 4px rgba(37, 99, 235, 0.16);
}

button {
    width: 100%;
    margin-top: 24px;
    padding: 15px 18px;
    border: none;
    border-radius: 13px;
    background: linear-gradient(135deg, var(--primary), var(--primary-dark));
    color: white;
    font-size: 1rem;
    font-weight: 800;
    cursor: pointer;
    box-shadow: 0 12px 26px rgba(37, 99, 235, 0.30);
    transition: transform 0.15s ease, box-shadow 0.15s ease;
}

button:hover {
    transform: translateY(-2px);
    box-shadow: 0 16px 34px rgba(37, 99, 235, 0.38);
}

button:active {
    transform: translateY(0);
}

a {
    color: var(--primary);
    font-weight: 800;
    text-decoration: none;
}

a:hover {
    text-decoration: underline;
}

code {
    display: inline-block;
    background: var(--code-bg);
    color: #3730a3;
    padding: 4px 8px;
    border-radius: 7px;
    font-family: Consolas, Monaco, monospace;
    font-size: 0.95rem;
}

.hint {
    margin-top: 24px;
    padding: 17px 18px;
    border-radius: 15px;
    background: #fffbeb;
    border: 1px solid #fde68a;
    border-left: 6px solid var(--warning);
}

.error {
    margin-top: 16px;
    padding: 13px 15px;
    border-radius: 13px;
    background: #fef2f2;
    border: 1px solid #fecaca;
    border-left: 6px solid var(--danger);
    color: #991b1b;
    font-weight: 800;
}

.success-box {
    margin-top: 20px;
    padding: 18px;
    border-radius: 16px;
    background: #f0fdf4;
    border: 1px solid #bbf7d0;
    border-left: 6px solid var(--success);
}

.warning-box {
    margin-top: 20px;
    padding: 18px;
    border-radius: 16px;
    background: #fff1f2;
    border: 1px solid #fecdd3;
    border-left: 6px solid var(--danger);
}

.steps {
    margin-top: 20px;
    padding: 18px;
    background: #f8fafc;
    border: 1px solid var(--border);
    border-radius: 16px;
}

.steps ol {
    margin-bottom: 0;
    padding-left: 22px;
    color: #374151;
}

.steps li {
    margin: 9px 0;
    line-height: 1.5;
}

.flag {
    margin-top: 20px;
    padding: 22px;
    border-radius: 16px;
    background: #ecfdf5;
    border: 1px solid #86efac;
    color: #065f46;
    font-size: 1.15rem;
}

.footer-note {
    margin-top: 22px;
    font-size: 0.92rem;
    color: #64748b;
}

.small-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    margin-top: 22px;
}

.mini-card {
    padding: 14px;
    border-radius: 14px;
    background: #f8fafc;
    border: 1px solid var(--border);
}

.mini-card strong {
    display: block;
    margin-bottom: 5px;
    color: #334155;
}

.mini-card span {
    color: var(--text-muted);
    font-size: 0.9rem;
}

@keyframes fadeIn {
    from {
        opacity: 0;
        transform: translateY(14px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

@media (max-width: 700px) {
    body {
        padding: 18px;
        align-items: flex-start;
    }

    .card {
        padding: 25px;
        border-radius: 20px;
    }

    .small-grid {
        grid-template-columns: 1fr;
    }
}
"""


LOGIN_PAGE = """
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>HTTP Cookie Obscurity Lab</title>
    <style>
        {{ styles|safe }}
    </style>
</head>
<body>
    <div class="card">
        <span class="badge">Local HTTP Lab</span>
        <h1>HTTP Cookie Obscurity Lab</h1>
        <p>
            This local Flask lab demonstrates a weak cookie-based access-control mistake.
            You will observe how HTTP requests, responses, headers, and cookies work.
        </p>

        <div class="small-grid">
            <div class="mini-card">
                <strong>GET</strong>
                <span>Loads pages like <code>/</code> and <code>/admin</code>.</span>
            </div>
            <div class="mini-card">
                <strong>POST</strong>
                <span>Sends login data to <code>/login</code>.</span>
            </div>
            <div class="mini-card">
                <strong>Cookie</strong>
                <span>Stores <code>admin=false</code> in the browser.</span>
            </div>
        </div>

        {% if error %}
            <div class="error">{{ error }}</div>
        {% endif %}

        <form method="POST" action="/login">
            <label for="username">Username</label>
            <input id="username" name="username" placeholder="student" required>

            <label for="password">Password</label>
            <input id="password" name="password" type="password" placeholder="ncldemo" required>

            <button type="submit">Log in</button>
        </form>

        <div class="hint">
            <strong>Learning hint:</strong>
            After logging in, open DevTools and inspect the response headers.
            Look for the <code>Set-Cookie</code> header and the browser cookie named <code>admin</code>.
        </div>
    </div>
</body>
</html>
"""


USER_PAGE = """
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>User Area</title>
    <style>
        {{ styles|safe }}
    </style>
</head>
<body>
    <div class="card">
        <span class="badge">Normal User Area</span>
        <h1>Logged In: Normal User</h1>

        <div class="success-box">
            <strong>Login successful.</strong>
            <p>You successfully logged in, but the application gave you a weak browser cookie:</p>
            <p><code>admin=false</code></p>
        </div>

        <div class="steps">
            <strong>What to test next:</strong>
            <ol>
                <li>Open DevTools using <code>F12</code> or right-click → Inspect.</li>
                <li>Go to the Application tab.</li>
                <li>Find the cookie named <code>admin</code>.</li>
                <li>Try visiting <a href="/admin">/admin</a>.</li>
            </ol>
        </div>

        <p class="footer-note">
            The app is hiding the admin page, but it is trusting a value stored inside your browser.
            That is the weakness this lab demonstrates.
        </p>
    </div>
</body>
</html>
"""


ADMIN_DENIED_PAGE = """
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Access Denied</title>
    <style>
        {{ styles|safe }}
    </style>
</head>
<body>
    <div class="card">
        <span class="badge">403 Forbidden</span>
        <h1>Access Denied</h1>

        <div class="warning-box">
            <strong>The admin dashboard checks only this browser cookie:</strong>
            <p><code>admin={{ admin_value }}</code></p>
        </div>

        <div class="steps">
            <strong>Learning challenge:</strong>
            <ol>
                <li>Open DevTools.</li>
                <li>Go to Application → Storage → Cookies.</li>
                <li>Open <code>http://127.0.0.1:8000</code>.</li>
                <li>Change <code>admin=false</code> to <code>admin=true</code>.</li>
                <li>Refresh this page.</li>
            </ol>
        </div>

        <p class="footer-note">
            This is intentionally vulnerable. A real application should never trust client-side cookie values for authorization.
        </p>
    </div>
</body>
</html>
"""


ADMIN_PAGE = """
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Admin Dashboard</title>
    <style>
        {{ styles|safe }}
    </style>
</head>
<body>
    <div class="card">
        <span class="badge">Admin Access Granted</span>
        <h1>Admin Dashboard</h1>

        <div class="success-box">
            <strong>You bypassed the weak access control.</strong>
            <p>The application trusted a cookie value that you were able to edit in the browser.</p>
        </div>

        <div class="flag">
            <strong>Hidden flag:</strong>
            <br>
            <code>{{ flag }}</code>
        </div>

        <div class="steps">
            <strong>Security lesson:</strong>
            <ol>
                <li>Cookies are stored on the client side.</li>
                <li>Users can view and modify cookies in DevTools.</li>
                <li>Authorization decisions must be verified on the server.</li>
                <li>Security by obscurity is not real security.</li>
            </ol>
        </div>

        <p class="footer-note">
            In a real application, use server-side sessions, signed cookies, proper authorization checks, and secure cookie flags.
        </p>
    </div>
</body>
</html>
"""


@app.route("/", methods=["GET"])
def index():
    """Serve a login form using a basic HTTP GET request."""
    return render_template_string(LOGIN_PAGE, error=None, styles=BASE_STYLES)


@app.route("/login", methods=["POST"])
def login():
    """
    Handle a login form submission using HTTP POST.

    Intentionally vulnerable behavior:
    - If credentials are correct, the server sets admin=false in a cookie.
    - The app later trusts that editable cookie for authorization.
    """
    username = request.form.get("username", "")
    password = request.form.get("password", "")

    if username == VALID_USERNAME and password == VALID_PASSWORD:
        response = make_response(redirect(url_for("user_area")))

        # Intentionally weak cookie:
        # - Not signed
        # - Not HttpOnly
        # - Not Secure
        # - Used later for authorization
        response.set_cookie("admin", "false")
        return response

    return render_template_string(
        LOGIN_PAGE,
        error="Invalid username or password.",
        styles=BASE_STYLES
    )


@app.route("/user", methods=["GET"])
def user_area():
    """Simple page shown after login so learners can inspect their cookie."""
    return render_template_string(USER_PAGE, styles=BASE_STYLES)


@app.route("/admin", methods=["GET"])
def admin():
    """
    Restricted dashboard.

    This route is intentionally broken. It grants access only because the
    browser cookie says admin=true. A user can change that value manually.
    """
    admin_cookie_value = request.cookies.get("admin", "missing")

    if admin_cookie_value == "true":
        return render_template_string(ADMIN_PAGE, flag=FLAG, styles=BASE_STYLES)

    return render_template_string(
        ADMIN_DENIED_PAGE,
        admin_value=admin_cookie_value,
        styles=BASE_STYLES
    ), 403


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=True)