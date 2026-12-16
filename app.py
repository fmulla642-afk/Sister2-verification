from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return """
    <html>
    <head><title>SISTER_2 Verification</title></head>
    <body style="background:#111;color:white;text-align:center;padding:50px;">
        <h1>🤖 SISTER_2</h1>
        <h2>Discord Verification</h2>
        <p>Welcome! Your verification website is ready.</p>
    </body>
    </html>
    """

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
