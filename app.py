from flask import Flask, request, jsonify
import sqlite3
import os
from datetime import datetime

# Configuration constants
DB_PATH = "/app/qr_data.db"
TABLE_SCHEMA = """
    CREATE TABLE IF NOT EXISTS qr_entries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        qr TEXT NOT NULL,
        location TEXT NOT NULL,
        date TIMESTAMP NOT NULL
    )
"""

app = Flask(__name__)


# Initialize database
def init_db():
    # Ensure the directory exists
    db_dir = os.path.dirname(DB_PATH)
    if not os.path.exists(db_dir):
        try:
            os.makedirs(db_dir, mode=0o755, exist_ok=True)
        except Exception as e:
            print(f"Error creating directory: {e}")
            raise

    # Check if we can write to the directory
    try:
        test_file = os.path.join(db_dir, ".test_write")
        with open(test_file, "w") as f:
            f.write("test")
        os.remove(test_file)
    except Exception as e:
        print(f"Error writing to directory: {e}")
        raise

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(TABLE_SCHEMA)
    conn.commit()
    conn.close()


# Helper function to parse date
def parse_date(date_input):
    if date_input is None:
        return datetime.now()

    # Try to parse as timestamp (seconds since epoch)
    try:
        timestamp = float(date_input)
        return datetime.fromtimestamp(timestamp)
    except ValueError:
        pass

    # Try to parse as ISO format date string
    try:
        return datetime.fromisoformat(date_input.replace("Z", "+00:00"))
    except ValueError:
        pass

    # If all else fails, use current time
    return datetime.now()


@app.route("/api/qr", methods=["POST"])
def create_qr_entry():
    data = request.get_json()

    # Validate required fields
    if not data or "qr" not in data or "location" not in data:
        return jsonify({"error": "Missing required fields: qr and location"}), 400

    qr = data["qr"]
    location = data["location"]
    date_input = data.get("date")

    # Parse date
    entry_date = parse_date(date_input)

    # Save to database
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        """
        INSERT INTO qr_entries (qr, location, date)
        VALUES (?, ?, ?)
    """,
        (qr, location, entry_date),
    )
    conn.commit()
    conn.close()

    return (
        jsonify(
            {
                "message": "QR entry created successfully",
                "id": c.lastrowid,
                "qr": qr,
                "location": location,
                "date": entry_date.isoformat(),
            }
        ),
        201,
    )


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0")  # nosec B104
