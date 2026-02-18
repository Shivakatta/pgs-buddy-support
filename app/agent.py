import ollama
import json
import re

def extract_filters(user_message):
    prompt = f"""
You are a JSON API.

Extract PG search filters from this message.

Return ONLY valid JSON.
Do NOT explain.
Do NOT add text.
Do NOT add markdown.

Format:
{{
  "max_budget": number or null,
  "wifi": true/false/null,
  "food": true/false/null,
  "washing_machine": true/false/null
}}

Message: {user_message}
"""

    response = ollama.chat(
        model='gemma:2b',
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0}
    )

    content = response['message']['content']

    # Clean up JSON
    cleaned = re.sub(r"```.*?```", "", content, flags=re.DOTALL).strip()
    cleaned = cleaned.replace("True", "true").replace("False", "false")

    try:
        data = json.loads(cleaned)
    except:
        print("Model returned invalid JSON:", cleaned)
        data = {}

    final_filters = {
        "max_budget": data.get("max_budget"),
        "wifi": data.get("wifi"),
        "food": data.get("food"),
        "washing_machine": data.get("washing_machine")
    }

    return final_filters
