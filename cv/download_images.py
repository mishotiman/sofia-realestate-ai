import requests
import psycopg2
import os
from dotenv import load_dotenv

# load .env file to establish db connection
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

# establish connection to database in conn variable
conn = psycopg2.connect(host     = os.getenv("DB_HOST"),
                        port     = os.getenv("DB_PORT"),
                        dbname   = os.getenv("DB_NAME"),
                        user     = os.getenv("DB_USER"),
                        password = os.getenv("DB_PASSWORD"))

# get a cursor object
cur = conn.cursor()

cur.execute("SELECT id, image_url FROM listing_images") 
rows = cur.fetchall() # returns list of rows as tuples after cur.execute command
# rows = [
#   ("uuid-1", "https://cdn3.focus.bg/...jpg"),
#   ("uuid-2", "https://cdn3.focus.bg/...jpg"),
#   ("uuid-3", "https://cdn3.focus.bg/...jpg"),
#   ... 624 more ...
# ]

# make data/images dir
os.makedirs("../data/images", exist_ok = True)

print(f"Downloading {len(rows)} images...")

# Download and save each image
for row in rows:
    id, image_url = row # tuple unpacking, instead of id = row[0]; image_url = row[1]
    response = requests.get(image_url)
    with open(f"../data/images/{id}.jpg", "wb") as f:
        f.write(response.content)
    print(f"Downloaded {id}.jpg")

# close cursor and connection to database
cur.close()
conn.close()