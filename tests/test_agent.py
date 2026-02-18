from app.agent import extract_filters

result = extract_filters(
    "Find PG under 8000 with wifi and food"
)

print("AI Extracted Filters:")
print(result)
