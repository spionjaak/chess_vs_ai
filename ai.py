import requests
from config import OPENAI_API_KEY

URL = "https://api.openai.com/v1/responses"

def get_ai_move(fen, legal_moves):
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json"
    }

    numbered = "\n".join(
        f"{i}: {m}" for i, m in enumerate(legal_moves)
    )

    data = {
        "model": "gpt-4.1-mini",
        "input": (
            "Igraj šah protiv čovjeka.\n"
            f"Stanje ploče (FEN): {fen}\n\n"
            "LEGALNI POTEZI:\n"
            f"{numbered}\n\n"
            "Vrati ISKLJUČIVO BROJ poteza koji želiš odigrati.\n"
            "Bez ikakvog dodatnog teksta."
        )
    }

    r = requests.post(URL, headers=headers, json=data)
    resp = r.json()

    try:
        text = resp["output"][0]["content"][0]["text"].strip()
        idx = int(text)
        if 0 <= idx < len(legal_moves):
            return legal_moves[idx]
    except:
        print("AI response error:", resp)

    return None
