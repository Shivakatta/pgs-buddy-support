from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from agent import extract_filters
from database import search_pgs
from utils import calculate_distance
from vector_db import add_pg_to_vector_db, search_pg_vector_db
import os
from dotenv import load_dotenv
import ollama
import re

# Load .env
load_dotenv()
USER_LAT = float(os.getenv("USER_LAT", "0"))
USER_LONG = float(os.getenv("USER_LONG", "0"))
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = os.getenv("HF_HUB_DISABLE_SYMLINKS_WARNING", "0")

app = FastAPI()

# Serve frontend files
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def root():
    with open("../static/index.html", "r", encoding="utf-8") as f:
        html_content = f.read()
    return HTMLResponse(content=html_content)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request model
class UserQuery(BaseModel):
    message: str
    user_lat: float = USER_LAT
    user_long: float = USER_LONG

# Detect if message is about PG
def is_pg_query(message: str):
    keywords = ["pg", "hostel", "rent", "room", "accommodation", "wifi", "food", "budget"]
    return any(word.lower() in message.lower() for word in keywords)

# Generate response from LLM
def generate_llm_response(message: str):
    response = ollama.chat(
        model="gemma:2b",
        messages=[{"role": "user", "content": message}],
        options={"temperature": 0.7}
    )
    return response["message"]["content"]

# Parse budget from text
def parse_budget(message: str):
    pattern = r"(?:under|below|max)\s*₹?\s*(\d+)"
    match = re.search(pattern, message, re.IGNORECASE)
    if match:
        return float(match.group(1))
    return None

# Chat endpoint
@app.post("/chat")
def chat_endpoint(data: UserQuery):
    user_message = data.message

    if is_pg_query(user_message):

        filters = extract_filters(user_message)

        if filters.get("max_budget") is None:
            budget = parse_budget(user_message)
            if budget:
                filters["max_budget"] = budget

        pgs = search_pgs(filters)

        if pgs:
            for pg in pgs:
                pg["distance"] = calculate_distance(
                    data.user_lat, data.user_long,
                    pg["latitude"], pg["longitude"]
                )

            sorted_pgs = sorted(pgs, key=lambda x: x["distance"])
            return {"type": "pg", "results": sorted_pgs[:5]}

        else:
            return {"type": "llm", "response": "No PGs found matching your criteria."}

    else:
        # Directly call Gemma
        llm_response = generate_llm_response(user_message)
        return {"type": "llm", "response": llm_response}
