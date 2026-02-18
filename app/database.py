import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Shiva@366",
        database="pgfinder"
    )

def search_pgs(filters):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    query = "SELECT * FROM pgs WHERE 1=1"
    values = []

    # Max budget filter
    if filters.get("max_budget") is not None:
        try:
            max_budget = float(filters["max_budget"])
            query += " AND cost <= %s"
            values.append(max_budget)
        except Exception as e:
            print(f"Invalid max_budget: {filters['max_budget']} error: {e}")

    # Boolean filters
    if filters.get("wifi") is True:
        query += " AND wifi = 1"
    elif filters.get("wifi") is False:
        query += " AND wifi = 0"

    if filters.get("food") is True:
        query += " AND food = 1"
    elif filters.get("food") is False:
        query += " AND food = 0"

    if filters.get("washing_machine") is True:
        query += " AND washing_machine = 1"
    elif filters.get("washing_machine") is False:
        query += " AND washing_machine = 0"

    print("Executing Query:", query)
    print("With Values:", values)

    cursor.execute(query, values)
    results = cursor.fetchall()
    conn.close()
    return results
