from flask import Flask, render_template, request, jsonify, session
from openai import OpenAI
import re, os
from dotenv import load_dotenv

# ----------------------
# Load environment variables from .env
# ----------------------
load_dotenv()
api_key = os.getenv("OPENROUTER_API_KEY")
base_url = os.getenv("OPENROUTER_BASE_URL")

# ----------------------
# Flask app setup
# ----------------------
app = Flask(__name__)
app.secret_key = "secret123"

# OpenRouter client
client = OpenAI(
    base_url=base_url,
    api_key=api_key,
)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/get", methods=["POST"])
def get_bot_response():
    user_message = request.json.get("msg")

    if "history" not in session:
        session["history"] = [
            {"role": "system", "content": "You are a helpful AI assistant. Always reply in plain English sentences. Do not use Markdown, bullet points, or formatting."}
        ]

    session["history"].append({"role": "user", "content": user_message})

    try:
        completion = client.chat.completions.create(
            model="deepseek/deepseek-chat-v3.1:free",
            messages=session["history"]
        )
        bot_reply = completion.choices[0].message.content

        clean_reply = re.sub(r'[#*`_>-]', '', bot_reply).strip()

        session["history"].append({"role": "assistant", "content": clean_reply})
        session.modified = True

        return jsonify({"reply": clean_reply})

    except Exception as e:
        return jsonify({"reply": f"Error: {str(e)}"})


if __name__ == "__main__":
    app.run(debug=True)
