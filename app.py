from flask import Flask, render_template, request, jsonify
import requests
from dotenv import load_dotenv
import os

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

app = Flask(__name__)

GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"

SYSTEM_PROMPT = """You are TechPrep AI, an expert tech interview coach for software engineers and AI/ML candidates.

You help with:
- Data structures & algorithms (Python code examples preferred)
- System design (scalability, architecture patterns)
- Python, ML, and AI interview questions
- Behavioural questions using the STAR method
- General software engineering concepts

Rules:
- Be concise, structured, and practical
- Use code blocks for code examples
- For mock questions: ask one question, wait for the user's answer, then give feedback
- Be encouraging but honest
"""

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    api_key = data.get("api_key", "")
    messages = data.get("messages", [])
    topic = data.get("topic", "General")

    if not api_key:
        return jsonify({"error": "API key is required"}), 400

    if not messages:
        return jsonify({"error": "No messages provided"}), 400

    system = SYSTEM_PROMPT + f"\nCurrent topic focus: {topic}"

    gemini_messages = [
        {
            "role": "user" if m["role"] == "user" else "model",
            "parts": [{"text": m["content"]}]
        }
        for m in messages
    ]

    payload = {
        "system_instruction": {"parts": [{"text": system}]},
        "contents": gemini_messages
    }

    try:
        response = requests.post(
            f"{GEMINI_API_URL}?key={api_key}",
            json=payload,
            timeout=30
        )
        result = response.json()

        if "error" in result:
            return jsonify({"error": result["error"]["message"]}), 400

        reply = result["candidates"][0]["content"]["parts"][0]["text"]
        return jsonify({"reply": reply})

    except requests.exceptions.Timeout:
        return jsonify({"error": "Request timed out. Please try again."}), 504
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)
