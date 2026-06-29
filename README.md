# HTTP Cookie Obscurity Lab

A lightweight local Flask web application that demonstrates an intentionally insecure cookie-based authorization mistake.

This mini-project was created after watching **NCL Summer LIVE - HTTP & HTTPS**. The goal is to reinforce the HTTP lifecycle concepts from the lesson: requests, responses, methods, paths, headers, cookies, and why security by obscurity is not real security.

> ⚠️ **Educational use only:** This app is intentionally vulnerable. Run it only on `localhost`. Do not deploy it online and do not copy this authentication pattern into a real application.

---

## What This Project Demonstrates

The app simulates a weak login system where the browser receives this cookie after logging in:

```http
Set-Cookie: admin=false
```

The `/admin` route does not use a real server-side session. Instead, it checks whether the browser cookie says:

```text
admin=true
```

Because users can edit their own browser cookies, this creates a simple privilege escalation vulnerability.

---

## Project Architecture

```text
http-cookie-obscurity-lab/
│
├── app.py              # Main Flask application
├── requirements.txt    # Python dependency list
├── README.md           # Exploit and learning guide
└── .gitignore          # Files Git should ignore
```

### HTTP Lifecycle Concepts

| Concept | How this project shows it |
|---|---|
| GET method | Visiting `/`, `/user`, and `/admin` loads pages from the server. |
| POST method | Submitting the login form sends credentials to `/login`. |
| Path | Each URL path has a different purpose: `/`, `/login`, `/user`, `/admin`. |
| Request headers | The browser sends request headers, including cookies after login. |
| Response headers | The server sends a `Set-Cookie` response header after successful login. |
| Cookies | The browser stores `admin=false`, but the user can manually change it. |
| Weak access control | `/admin` trusts the cookie instead of verifying authorization on the server. |

---

## How to Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/http-cookie-obscurity-lab.git
cd http-cookie-obscurity-lab
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows PowerShell**

```bash
.venv\Scripts\Activate.ps1
```

**macOS/Linux**

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the Flask app

```bash
python app.py
```

Then open:

```text
http://127.0.0.1:8000
```

---

## Demo Credentials

```text
Username: student
Password: ncldemo
```

---

# Exploit & Learn Guide

## Goal

Bypass the restricted `/admin` page by manually changing the browser cookie from:

```text
admin=false
```

to:

```text
admin=true
```

Then refresh `/admin` to reveal the hidden flag.

---

## Step 1: Open the App

Start the Flask server:

```bash
python app.py
```

Open your browser and go to:

```text
http://127.0.0.1:8000
```

You should see a simple login form.

---

## Step 2: Log In Normally

Use the demo credentials:

```text
Username: student
Password: ncldemo
```

Click **Log in**.

You should be redirected to `/user`.

---

## Step 3: Observe the HTTP Response Header

Open Developer Tools:

- Press `F12`, or
- Right-click the page and choose **Inspect**.

Go to the **Network** tab.

Log in again if needed so you can capture the `/login` request.

Click the `/login` request and look at the response headers. You should see something similar to:

```http
Set-Cookie: admin=false; Path=/
```

This means the server told the browser to store a cookie named `admin` with the value `false`.

---

## Step 4: Visit the Restricted Page

Go to:

```text
http://127.0.0.1:8000/admin
```

You should see **Access Denied** because your current cookie is:

```text
admin=false
```

---

## Step 5: Manually Edit the Cookie

Open Developer Tools again.

In Chrome or Edge:

1. Go to the **Application** tab.
2. In the left sidebar, find **Storage**.
3. Expand **Cookies**.
4. Click `http://127.0.0.1:8000`.
5. Find the cookie named `admin`.
6. Change its value from `false` to `true`.

In Firefox:

1. Go to the **Storage** tab.
2. Expand **Cookies**.
3. Click `http://127.0.0.1:8000`.
4. Find `admin`.
5. Change the value from `false` to `true`.

---

## Step 6: Refresh `/admin`

Refresh this page:

```text
http://127.0.0.1:8000/admin
```

The app now grants access because it trusts the edited cookie.

You should see the hidden flag:

```text
FLAG{cookies_are_not_access_control}
```

---

## Why This Is Vulnerable

This is a **security by obscurity** mistake because the app assumes users will not notice or modify the cookie.

The problem is not that cookies exist. Cookies are normal in web applications. The problem is that this app uses a client-controlled cookie as the only proof of admin privileges.

A browser cookie should not be treated as trusted authorization data unless it is protected and verified by the server.

---

## How a Real App Should Fix This

A secure version should use server-side authorization. For example:

- Store user roles in a database or server-side session.
- Use signed session cookies if storing session data in cookies.
- Never trust a plain value like `admin=true` from the browser.
- Set secure cookie attributes such as `HttpOnly`, `Secure`, and `SameSite` where appropriate.
- Re-check authorization on every restricted route.

---

## What I Learned

This project helped me understand that:

- HTTP requests use methods such as `GET` and `POST`.
- URLs are separated into paths such as `/login` and `/admin`.
- Servers use response headers like `Set-Cookie` to tell browsers to store cookies.
- Browsers send cookies back to the server in later request headers.
- Cookies can be inspected and modified in Developer Tools.
- Client-side values should never be trusted for authorization.
- Security by obscurity fails because hidden values can often be discovered and changed.
