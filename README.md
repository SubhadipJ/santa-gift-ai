# 🎅 Secret Santa Gift Suggester

A fun little web app for the SAP Labs Whitefield (Cloud for Customers / Sales Cloud) team.

It asks a few questions about a colleague's child and uses **Groq** (free tier) with **openai/gpt-oss-120b** to suggest cool, card-style gift ideas with Amazon and Flipkart search links.

## Get a Free Groq API Key

1. Go to → https://console.groq.com/keys
2. Sign in or create a free account
3. Click **Create API key**
4. Copy the key (starts with `gsk_...`)

## Quick Local Setup

1. Create a virtual environment (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate          # Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set your Groq API key:
   - Open `.env` and replace the placeholder:
     ```
     GROQ_API_KEY=gsk_your-key-here
     ```

4. Run the app:
   ```bash
   python app.py
   ```

5. Open http://localhost:8080 in your browser.

## Test via curl

```bash
curl -X POST http://localhost:8080/suggest \
  -H "Content-Type: application/json" \
  -d '{"age": "10", "gender": "Boy", "interests": "Lego, gaming", "personality": "energetic", "extra": "likes dinosaurs"}'
```

## Deploy to SAP BTP (Cloud Foundry)

```bash
cf login -a https://api.cf.<region>.hana.ondemand.com
cf push
cf set-env secret-santa-gifts GROQ_API_KEY "your-real-groq-key"
cf restage secret-santa-gifts
```

Then share the generated route with your team.

## Notes

- Provider: [Groq](https://groq.com) — free tier, no credit card required
- Model: `openai/gpt-oss-120b`
- Results returned as structured cards with Amazon India + Flipkart search links
- Designed for free BTP trial (256 MB memory)
