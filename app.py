
import os
import secrets
import requests
from flask import Flask, redirect, request, session

app = Flask(__name__)

app.secret_key = os.environ.get("SESSION_SECRET", "temporary-change-this")

CLIENT_ID = os.environ.get("DISCORD_CLIENT_ID")
CLIENT_SECRET = os.environ.get("DISCORD_CLIENT_SECRET")
REDIRECT_URI = "https://sister2-verification.onrender.com/callback"

@app.route("/")
def home():
    return """
    <html>
    <body style="background:#111;color:white;text-align:center;padding:50px;font-family:Arial">
    <h1>🤖 SISTER_2</h1>
    <h2>Discord Linked Roles Verification</h2>
    <p>Welcome to the SISTER_2 verification website.</p>
    <a style="color:#00ffff" href="/login">Connect Discord</a>
    </body>
    </html>
    """

@app.route("/login")
def login():
    if not CLIENT_ID or not CLIENT_SECRET:
        return "Discord settings are not configured yet.", 500

    state = secrets.token_urlsafe(32)
    session["oauth_state"] = state

    url = (
        "https://discord.com/oauth2/authorize"
        f"?client_id={CLIENT_ID}"
        "&response_type=code"
        f"&redirect_uri={REDIRECT_URI}"
        "&scope=identify%20role_connections.write"
        f"&state={state}"
    )
    return redirect(url)

@app.route("/callback")
def callback():
    if request.args.get("error"):
        return "Discord authorization was cancelled."

    if request.args.get("state") != session.pop("oauth_state", None):
        return "Invalid verification session.", 400

    code = request.args.get("code")
    if not code:
        return "Authorization code missing.", 400

    token_response = requests.post(
        "https://discord.com/api/v10/oauth2/token",
        data={
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": REDIRECT_URI
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=20
    )

    if not token_response.ok:
        return "Discord token exchange failed.", 400

    access_token = token_response.json()["access_token"]

    user_response = requests.get(
        "https://discord.com/api/v10/users/@me",
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=20
    )

    if not user_response.ok:
        return "Could not read Discord account.", 400

    user = user_response.json()

    return f"""
    <html>
    <body style="background:#111;color:white;text-align:center;padding:50px;font-family:Arial">
    <h1>✅ Discord connected!</h1>
    <p>Welcome, {user.get("username", "Discord user")}.</p>
    <p>SISTER_2 verification is not finished yet.</p>
    </body>
    </html>
    """

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

