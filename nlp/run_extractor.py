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
cur.execute("SELECT id, description FROM listings")

for row in cur.fetchall():
    listing_id, description = row
    features = extract_features(description)
    cur.execute(
        "INSERT INTO nlp_features (listing_id, nearby_metro, nearby_university, is_furnished, has_balcony, heating_type, has_roommates," \
        "nearby_supermarket, nearby_park, has_parking) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
        (listing_id, features["nearby_metro"], features["nearby_university"], features["is_furnished"], features["has_balcony"], features["heating_type"], features["has_roommates"],
         features["nearby_supermarket"], features["nearby_park"], features["has_parking"])
    )
    conn.commit()

cur.close()
conn.close()