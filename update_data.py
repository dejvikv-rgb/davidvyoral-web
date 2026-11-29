import os
import re
import json
from datetime import datetime, timezone
from google import genai
from google.genai import types

def main():
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Chybi GEMINI_API_KEY v GitHub Secrets!")

    client = genai.Client(api_key=api_key)
    prompt = (
        "Vyhledej aktualni dnesni financni a burzovni zpravy (USA, Evropa, tech/AI, sazby Fed/CNB, zlato) "
        "a vrat POUZE cisty validni JSON objekt bez jakéhokoli textu okolo a bez markdown znacek ```json. "
        "Struktura musi byt presne tato: "
        '{"updatedAt": "ISO", "fxRate": 23.5, '
        '"news": [{"title": "Nadpis cesky", "impact": "Pozitivni", "tickers": ["NVDA"], "summary": "Shrnuti cesky", "action": "Co to znamena pro nas & Jak z toho vytezit"}], '
        '"radar": [{"ticker": "NOW", "name": "ServiceNow", "status": "Prilezitost", "note": "Zduvodneni cesky"}], '
        '"whales": [{"investor": "Warren Buffett", "topHoldings": ["AAPL", "AXP"], "recentMove": "Popis posledniho 13F kroku cesky"}], '
        '"prices": {"CSPX": 620.0, "NOW": 950.0, "NVDA": 140.0, "XAU": 2650.0}}'
    )

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            tools=[{"google_search": {}}],
            temperature=0.2
        )
    )

    raw = (response.text or "").strip()
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if not match:
        raise ValueError(f"Model nevratil JSON. Odpoved: {raw[:300]}")

    data = json.loads(match.group(0))
    data["updatedAt"] = datetime.now(timezone.utc).isoformat()

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("OK: data.json uspesne vygenerovan.")

if __name__ == "__main__":
    main()
