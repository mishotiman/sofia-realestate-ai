from fastapi import FastAPI
import psycopg2
from psycopg2.extras import RealDictCursor
import os
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

app = FastAPI(title = "Sofia Real Estate API") # Creates API app

def get_db_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        cursor_factory=RealDictCursor
    )

@app.get("/")
def root():
    return {"message": "Sofia Real Estate INtelligence Pipeline API"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/listings") # When URL ending with /listings is requested (GET), run this function
def get_listings():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM listings LIMIT 50")
    listings = cur.fetchall()
    cur.close()
    conn.close()
    return listings

@app.get("/listings/enriched")
def get_enriched_listings():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT l.*, 
               n.is_furnished, n.has_balcony, n.heating_type,
               n.nearby_metro, n.nearby_park, n.has_parking,
               n.nearby_university, n.nearby_supermarket
        FROM listings l
        LEFT JOIN nlp_features n ON l.id = n.listing_id
        WHERE l.is_active = TRUE
        LIMIT 100
    """)
    listings = cur.fetchall()
    cur.close()
    conn.close()
    return listings

@app.get("/listings/{listing_id}/images")
def get_listing_images(listing_id: str):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, image_url, image_type, confidence FROM listing_images WHERE listing_id = %s",
        (listing_id,)
    )
    images = cur.fetchall()
    cur.close()
    conn.close()
    return images