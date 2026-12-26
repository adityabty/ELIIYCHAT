
import httpx
from config import AI_API_KEY, AI_BASE_URL, AI_MODEL


async def ask_ai(messages):
    if not AI_API_KEY:
        return "AI API key configure nahi hai."

    try:
        async with httpx.AsyncClient(timeout=45) as client:
            response = await client.post(
                AI_BASE_URL.rstrip("/") + "/chat/completions",
                headers={
                    "Authorization": f"Bearer {AI_API_KEY}"
                },
                json={
                    "model": AI_MODEL,
                    "messages": messages,
                    "max_tokens": 700
                }
            )

            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"]

    except Exception as error:
        print("AI error:", repr(error))
        return "AI abhi unavailable hai. Thodi der baad try karo."
      
