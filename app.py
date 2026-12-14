import os
import time
import threading
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "change-this-secret")

API = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"
print("TOKEN EXISTS:", bool(TELEGRAM_BOT_TOKEN))
print("TOKEN HAS COLON:", ":" in TELEGRAM_BOT_TOKEN)
print("TOKEN STARTS WITH BOT:", TELEGRAM_BOT_TOKEN.startswith("bot"))
print("TOKEN HAS SPACES:", TELEGRAM_BOT_TOKEN != TELEGRAM_BOT_TOKEN.strip())

def send_telegram(message, chat_id=None):
    if not TELEGRAM_BOT_TOKEN:
        raise RuntimeError("Missing Telegram token")

    return requests.post(
        f"{API}/sendMessage",
        json={
            "chat_id": chat_id or TELEGRAM_CHAT_ID,
            "text": message
        },
        timeout=15
    )


def telegram_listener():
    offset = None

    # تفعيل استقبال الرسائل عبر polling
    try:
        requests.post(f"{API}/deleteWebhook", timeout=15)
    except Exception as e:
        print("Webhook setup error:", e)

    while True:
        try:
            params = {"timeout": 25}
            if offset is not None:
                params["offset"] = offset

            response = requests.get(
                f"{API}/getUpdates",
                params=params,
                timeout=35
            )
            updates = response.json()

            if not updates.get("ok"):
                print("Telegram error:", updates)
                time.sleep(5)
                continue

            for update in updates.get("result", []):
                offset = update["update_id"] + 1
                message = update.get("message", {})
                chat = message.get("chat", {})
                chat_id = chat.get("id")
                text = message.get("text", "")

                if text.startswith("/start"):
                    send_telegram(
                        "🎯 أهلاً بك في صياد الشارت!\n\n"
                        "🐺 بوت التنبيهات الفنية.\n"
                        "📊 نستقبل إشارات الصعود والهبوط.\n\n"
                        "⚠️ الإشارات تجريبية وليست ضماناً للربح.",
                        chat_id
                    )

                elif text.startswith("/help"):
                    send_telegram(
                        "أهلاً بك في صياد الشارت.\n"
                        "نظام استقبال تنبيهات التداول من TradingView.",
                        chat_id
                    )

        except Exception as e:
            print("Listener error:", e)
            time.sleep(5)


@app.get("/")
def home():
    return jsonify({
        "project": "صياد الشارت",
        "status": "running",
        "telegram": "enabled"
    })


@app.post("/alert")
def alert():
    supplied_secret = request.args.get("key", "")

    if supplied_secret != WEBHOOK_SECRET:
        return jsonify({"error": "unauthorized"}), 401

    data = request.get_json(silent=True) or {}

    symbol = str(data.get("symbol", "غير محدد"))
    direction = str(data.get("direction", "")).upper()
    timeframe = str(data.get("timeframe", "غير محدد"))
    price = str(data.get("price", "غير محدد"))
    reason = str(data.get("reason", "تنبيه فني"))

    if direction not in ("UP", "DOWN", "CALL", "PUT", "صعود", "هبوط"):
        return jsonify({"error": "Invalid direction"}), 400

    label = (
        "🟢 صعود محتمل"
        if direction in ("UP", "CALL", "صعود")
        else "🔴 هبوط محتمل"
    )

    message = (
        "🎯 صياد الشارت\n"
        f"{label}\n"
        f"الأصل: {symbol}\n"
        f"الفريم: {timeframe}\n"
        f"السعر: {price}\n"
        f"السبب: {reason}\n\n"
        "⚠️ تنبيه فني تجريبي وليس توصية أو ضماناً للربح."
    )

    try:
        result = send_telegram(message)
        result.raise_for_status()
        return jsonify({"ok": True})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if TELEGRAM_BOT_TOKEN:
    threading.Thread(
        target=telegram_listener,
        daemon=True
    ).start()
print("صياد الشارت: Telegram listener started", flush=True)

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8080"))
    )
