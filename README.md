# Sofia Real Estate Price Intelligence Pipeline

An end-to-end AI/ML pipeline that scrapes Bulgarian real estate listings from imot.bg, extracts structured features from free-text descriptions using NLP, classifies property photos with a fine-tuned deep learning model, stores everything in a normalized PostgreSQL database, and serves it all through a REST API + interactive dashboard.

Built as a personal portfolio project to demonstrate full-stack data science skills — and to help me find a place to rent in Sofia.

## What This Project Does

| Component | Tech | Purpose |
|-----------|------|---------|
| **Data Pipeline** | Scrapy, PostgreSQL, Docker | Scrapes listings + photos from imot.bg, cleans data, stores in DB |
| **NLP Module** | Python | Extracts 9 structured features from Bulgarian-language descriptions |
| **CV Module** | PyTorch, ResNet18 | Classifies property photos into 5 categories using transfer learning |
| **API + Dashboard** | FastAPI, Streamlit, Plotly | Exposes data via REST endpoints, interactive web dashboard |

## Screenshots

### Main Dashboard
![Dashboard main view](docs/screenshots/dashboard_main.png)

### Average Price Analysis
![Price chart by neighbourhood](docs/screenshots/dashboard_chart.png)

### Photo Gallery (with CV classification)
![Photo gallery](docs/screenshots/dashboard_photos.png)

## Architecture

```
imot.bg ──► Scrapy Spider ──► PostgreSQL
                                  │
                ┌─────────────────┴────────────────┐
                ▼                                  ▼
          NLP Extractor                       CV Classifier
       (Bulgarian text → 9 features)    (ResNet18 → 5 categories)
                │                                  │
                └─────────────► PostgreSQL ◄───────┘
                                  │
                                  ▼
                          FastAPI (REST endpoints)
                                  │
                                  ▼
                        Streamlit Dashboard (UI)
```

## Key Stats

- **65+ listings scraped** across 30+ Sofia neighbourhoods
- **624 property images** downloaded and processed
- **9 NLP features** extracted from Bulgarian text (heating type, metro proximity, furnished, etc.)
- **78% validation accuracy** on the image classifier using transfer learning with only 159 labeled training images
- **5+ REST endpoints** serving listings, enriched data, and listing-specific images
- **Interactive dashboard** with filters, charts, and photo gallery

## Tech Stack

- **Languages:** Python, SQL, Bash
- **Web Scraping:** Scrapy
- **Database:** PostgreSQL (Docker)
- **ML:** PyTorch, torchvision (ResNet18, transfer learning, data augmentation)
- **Backend:** FastAPI, uvicorn, psycopg2
- **Frontend:** Streamlit, Plotly
- **Tooling:** Git, Docker Desktop, VS Code, Git Bash, python-dotenv

## Quick Start

### Prerequisites
- Python 3.10+
- Docker Desktop
- Git

### Setup

```bash
# Clone the repository
git clone https://github.com/mishotiman/sofia-realestate-ai.git
cd sofia-realestate-ai

# Create and activate virtual environment
python -m venv venv
source venv/Scripts/activate  # Windows Git Bash

# Install dependencies
pip install -r requirements.txt

# Start PostgreSQL container
docker run --name sofia_realestate_db \
  -e POSTGRES_DB=sofia_realestate \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=localdev123 \
  -p 5432:5432 \
  -d postgres:16-alpine

# Create database schema
docker exec -i sofia_realestate_db psql -U postgres -d sofia_realestate < database/schema.sql

# Configure environment
cp .env.example .env  # then edit .env with your credentials
```

### Run the pipeline

```bash
# 1. Scrape listings
cd scraper
scrapy crawl imot_spider -s CLOSESPIDER_ITEMCOUNT=100

# 2. Extract NLP features
cd ../nlp
python run_extraction.py

# 3. Download images
cd ../cv
python download_images.py

# 4. Train the CV model (optional - requires labeled data in data/training/)
python train.py

# 5. Classify all images
python predict.py
```

### Launch the API + Dashboard

In **terminal 1** (FastAPI backend):

```bash
cd api
uvicorn main:app --reload
# Visit http://127.0.0.1:8000/docs for the interactive Swagger UI
```

In **terminal 2** (Streamlit dashboard):

```bash
cd api
streamlit run dashboard.py
# Opens http://localhost:8501 in your browser
```

## Project Structure

```
sofia-realestate-ai/
├── scraper/              # Scrapy spider + pipeline for imot.bg
│   ├── sofia_realestate/
│   │   ├── spiders/
│   │   │   └── imot_spider.py
│   │   ├── pipelines.py
│   │   └── settings.py
│   └── scrapy.cfg
├── database/             # PostgreSQL schema
│   └── schema.sql
├── nlp/                  # Bulgarian text feature extractor
│   ├── extractor.py
│   └── run_extraction.py
├── cv/                   # Computer vision module
│   ├── download_images.py
│   ├── train.py
│   └── predict.py
├── api/                  # FastAPI backend + Streamlit dashboard
│   ├── main.py           # REST API
│   ├── dashboard.py      # Interactive dashboard
│   └── .streamlit/       # Theme config
├── docs/                 # Screenshots and documentation
├── data/                 # (gitignored) scraped images + model files
├── requirements.txt
└── README.md
```

## Highlights / What I Learned

- **Data engineering:** Designed a normalized PostgreSQL schema with foreign keys and cascading deletes from scratch
- **Web scraping at scale:** Handled anti-bot protections (User-Agent, rate limiting), missing fields with try/except, and pagination
- **Transfer learning:** Improved model accuracy from 59% → 78% by adding data augmentation and freezing pretrained layers
- **Hybrid NLP:** Used keyword extraction as a stepping stone toward training a future supervised classifier
- **Backend development:** Built REST API endpoints with FastAPI, including path parameters and SQL JOIN queries
- **Frontend development:** Created an interactive Streamlit dashboard with filters, charts, and photo galleries
- **Production patterns:** Docker, .env-based secrets, structured logging, modular codebase

## Potential Next Steps

- [ ] Train a supervised NLP classifier using the keyword labels as ground truth
- [ ] Mark expired listings with `is_active = false` via periodic re-checking
- [ ] Deploy to cloud (AWS RDS + EC2 + S3)
- [ ] Add CI/CD with GitHub Actions
- [ ] Extend to other cities (Plovdiv, Varna)

## Acknowledgments

This project was developed with **Claude Opus 4.6/4.7** (Anthropic) as an AI coding assistant. Claude served as a step-by-step guide and mentor — explaining concepts, reviewing code, suggesting fixes, and quizzing me throughout the build. Most of the code (80-90%) was written by hand following the assistant's guidance, with the goal of genuinely learning the underlying technologies rather than copy-pasting solutions.

## Author

**Michail Timanov** — CS Bachelor's student at TU Eindhoven.

[GitHub](https://github.com/mishotiman) · Sofia, Bulgaria
