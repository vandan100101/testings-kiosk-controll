from flask import Flask, render_template, request, jsonify
import requests
import base64
import os

app = Flask(__name__)

PAYMONGO_SECRET_KEY = os.getenv("PAYMONGO_SECRET_KEY")

headers = {
    "Authorization": "Basic " + base64.b64encode(
        (PAYMONGO_SECRET_KEY + ":").encode()
    ).decode(),
    "Content-Type": "application/json"
}

# -------------------------------
# Generate Static QR
# -------------------------------
@app.route("/", methods=["GET"])
def index():
    url = "https://api.paymongo.com/v1/qrph/generate"

    payload = {
        "data": {
            "attributes": {
                "kind": "instore",
                "notes": "Test Static QR - ₱1 Manual Input"
            }
        }
    }

    response = requests.post(url, json=payload, headers=headers)
    data = response.json()

    qr_base64 = data["data"]["attributes"]["qr_image"]
    qr_image = qr_base64.split(",")[1]

    with open("static/qr.png", "wb") as f:
        f.write(base64.b64decode(qr_image))

    return render_template("index.html")

# -------------------------------
# Webhook (Payment Confirmation)
# -------------------------------
@app.route("/webhook", methods=["POST"])
def webhook():
    event = request.json

    if event["data"]["attributes"]["type"] == "qrph.payment.paid":
        amount = event["data"]["attributes"]["amount"] / 100
        print(f"✅ PAYMENT CONFIRMED: ₱{amount}")

    return jsonify({"status": "ok"}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
