import os
import json
import re
from flask import Flask, render_template, request, jsonify
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Groq via OpenAI-compatible endpoint (free tier, open-source models)
client = OpenAI(
    api_key=os.environ.get("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)

MODEL = "openai/gpt-oss-120b"

SYSTEM_PROMPT = """You are a witty, helpful gift suggestion expert for a Secret Santa party
at SAP Labs India, Whitefield (Cloud for Customers / Sales Cloud team).
The team members are mostly software developers, senior developers and architects —
many are "anything is fine" types, so you need to give concrete, cool ideas.

Suggest 5 creative, practical and fun gift ideas for a child based on the details provided.
Rules:
- Keep suggestions realistic for Indian parents / Secret Santa budgets (mostly ₹500 – ₹3000 range).
- Mix classic + modern + a little tech-flavored where it makes sense.
- Make each suggestion short, exciting and specific (include why it fits).
- Tone: friendly, slightly playful, never boring.

You MUST respond ONLY with valid JSON — no markdown, no code fences, no extra text — in this exact structure:
{
  "subtitle": "5 Cool Secret-Santa Picks (₹500–₹3,000) for a <age>-yr-old <short creative description of the child>",
  "gifts": [
    {
      "name": "Gift Name Here",
      "price_range": "₹500 – ₹800",
      "description": "One or two sentences on why this gift fits perfectly.",
      "search_query": "best search term to find this on Amazon India"
    }
  ]
}
"""

@app.route("/")
def index():
    return render_template("index.html")

APP_API_KEY = os.environ.get("APP_API_KEY")

@app.route("/suggest", methods=["POST"])
def suggest():
    if APP_API_KEY:
        auth = request.headers.get("X-API-Key", "")
        if auth != APP_API_KEY:
            return jsonify({"error": "Unauthorized"}), 401

    data = request.json or {}

    age = data.get("age", "").strip()
    gender = data.get("gender", "").strip()
    interests = data.get("interests", "").strip()
    personality = data.get("personality", "").strip()
    extra = data.get("extra", "").strip()

    if not age or not interests:
        return jsonify({"error": "Age and interests are required"}), 400

    user_prompt = f"""
Child details for gift suggestions:
- Age: {age}
- Gender / preferred style: {gender or "not specified"}
- Main interests / hobbies: {interests}
- Personality / vibe: {personality or "not specified"}
- Any extra notes: {extra or "none"}

Please give 5 cool gift ideas.
"""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.85,
            max_tokens=1200,
        )
        raw = response.choices[0].message.content.strip()
        raw = re.sub(r'^```(?:json)?\s*', '', raw)
        raw = re.sub(r'\s*```$', '', raw)
        gifts_data = json.loads(raw)
        return jsonify(gifts_data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port, debug=True)
