import psycopg2
from dotenv import load_dotenv
import os

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '..', '.env'))

class PostgresPipeline:
    conn = None
    cursor = None
    
    def open_spider(self, spider):
        self.conn = psycopg2.connect(host = os.getenv("DB_HOST"), port = os.getenv("DB_PORT"), dbname = os.getenv("DB_NAME"), user = os.getenv("DB_USER"), password = os.getenv("DB_PASSWORD"))
        self.cursor = self.conn.cursor()

    def close_spider(self, spider):
        self.cursor.close()
        self.conn.close()

    def process_item(self, item, spider):
        try:
            self.cursor.execute(
            "INSERT INTO listings " 
            "(external_id, url, title, description, property_type, " 
            "neighbourhood, price, currency, area_sqm, floor, " 
            "total_floors, rooms) " 
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id", 
            (item["external_id"],
             item["url"],
             item["title"],
             item["description"],
             item["property_type"],
             item["neighbourhood"],
             item["price"],
             item["currency"],
             item["area_sqm"],
             item["floor"],
             item["total_floors"],
             item["rooms"])
            )
            listing_id = self.cursor.fetchone()[0]

            if item.get("image_urls"):
                for i_url in item["image_urls"]: # i_url is an image url
                    self.cursor.execute(
                        "INSERT INTO listing_images (listing_id, image_url) VALUES (%s, %s)",
                        (listing_id,
                        i_url)
                    )

            self.conn.commit()

        except Exception as e:
            print(f"DATABASE ERROR: {e}")
            self.conn.rollback()

        return item
