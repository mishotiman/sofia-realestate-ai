import psycopg2
from dotenv import load_dotenv
from extractor import extract_features
import os

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

conn = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)
cur = conn.cursor()
cur.execute("SELECT external_id, description FROM listings LIMIT 5")

for row in cur.fetchall():
    external_id, description = row
    features = extract_features(description)
    print(f"\nListing: {external_id}")
    for key, value in features.items():
        if value:
            print(f"  {key}: {value}")

cur.close()
conn.close()