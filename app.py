import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "change-this-secret")

def send_telegram(message):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        raise RuntimeError("Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID")
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    response = requests.post(url, json={
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "disable_web_page_preview": True
    }, timeout=15)
    response.raise_for_status()
    return response.json()

@app.get("/")
def home():
    return jsonify({
        "project": "صياد الشارت",
        "status": "running",
        "note": "Receives TradingView alerts and forwards them to Telegram."
    })

@app.post("/alert")
def alert():
    supplied_secret = request.args.get("key", "")
    if supplied_secret != WEBHOOK_SECRET:
        return jsonify({"error": "unauthorized"}), 401

    data = request.get_json(silent=True) or {}
    symbol = str(data.get("symbol", "غير محدد"))
    direction = str(data.get("direction", "غير محدد")).upper()
    timeframe = str(data.get("timeframe", "غير محدد"))
    price = str(data.get("price", "غير محدد"))
    reason = str(data.get("reason", "تنبيه فني"))

    if direction not in ("UP", "DOWN", "CALL", "PUT", "صعود", "هبوط"):
        return jsonify({"error": "direction must be UP/DOWN/CALL/PUT"}), 400

    label = "🟢 صعود محتمل" if direction in ("UP", "CALL", "صعود") else "🔴 هبوط محتمل"
    message = (
        "🎯 صياد الشارت\\n"
        f"{label}\\n"
        f"الأصل: {symbol}\\n"
        f"الفريم: {timeframe}\\n"
        f"السعر: {price}\\n"
        f"السبب: {reason}\\n\\n"
        "⚠️ تنبيه فني تجريبي وليس توصية أو ضماناً للربح. تحقق من الشارت قبل أي قرار."
    )
    try:
        result = send_telegram(message)
        return jsonify({"ok": True, "telegram": result.get("ok", False)})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8080")))
