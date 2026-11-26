#!/usr/bin/env python3
# ============================================================
# عبدالله شات - نسخة ويب (Flask)
# ============================================================
import os
import requests
from flask import Flask, request, jsonify, render_template, session
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-me-please")

# إعدادات OpenRouter - المفتاح يُقرأ من متغيرات البيئة (Environment Variables)
# لا تكتب المفتاح هنا أبداً في الكود مباشرة
API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = os.environ.get("OPENROUTER_MODEL", "deepseek/deepseek-chat-v3-0324:free")
SITE_URL = os.environ.get("SITE_URL", "https://example.com")
SITE_NAME = "Abdullah Chat"

SYSTEM_PROMPT = (
    "You are Abdullah Chat, a helpful, honest AI coding and conversation assistant. "
    "You assist with programming, answer questions clearly, and follow standard AI safety guidelines."
)

MAX_HISTORY = 20  # أقصى عدد رسائل تُحفظ في الجلسة عشان مانستهلكش ذاكرة كتير


@app.route("/")
def index():
    return render_template("index.html", model=DEFAULT_MODEL)


@app.route("/api/chat", methods=["POST"])
def chat():
    if not API_KEY:
        return jsonify({"error": "لم يتم ضبط مفتاح API على السيرفر (OPENROUTER_API_KEY)."}), 500

    data = request.get_json(silent=True) or {}
    user_message = (data.get("message") or "").strip()
    if not user_message:
        return jsonify({"error": "الرسالة فارغة."}), 400

    history = session.get("history", [])
    history.append({"role": "user", "content": user_message})

    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history[-MAX_HISTORY:]

    try:
        resp = requests.post(
            f"{BASE_URL}/chat/completions",
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "HTTP-Referer": SITE_URL,
                "X-Title": SITE_NAME,
                "Content-Type": "application/json",
            },
            json={
                "model": DEFAULT_MODEL,
                "messages": messages,
                "max_tokens": 2000,
                "temperature": 0.7,
            },
            timeout=60,
        )
        resp.raise_for_status()
        reply = resp.json()["choices"][0]["message"]["content"]
    except requests.exceptions.Timeout:
        return jsonify({"error": "انتهت مهلة الاتصال بالسيرفر."}), 504
    except requests.exceptions.HTTPError as e:
        return jsonify({"error": f"خطأ من الخادم: {e}"}), 502
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"خطأ في الاتصال: {e}"}), 502
    except (KeyError, IndexError):
        return jsonify({"error": "استجابة غير متوقعة من الخادم."}), 502

    history.append({"role": "assistant", "content": reply})
    session["history"] = history[-MAX_HISTORY:]

    return jsonify({"reply": reply, "time": datetime.now().strftime("%H:%M:%S")})


@app.route("/api/reset", methods=["POST"])
def reset():
    session.pop("history", None)
    return jsonify({"ok": True})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
