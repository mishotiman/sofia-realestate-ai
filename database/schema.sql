/*

listings
-- Identifiers
    id
    external_id
    url
-- Basic info
    title
    description
    property_type
    listing_type - rent or sale
-- Location
    city
    neighbourhood
-- Property details
    price
    currency
    area_sqm
    floor
    total_floors
    rooms
    year_built
    construction - brick, panel, etc.
-- Metadata
    scraped_at - when we scraped it
    updated_at - when we last checked it
    raw_html - store the original page for preprocessing

listing_images
    id
    listing_id 
    image_url

*/

CREATE TABLE IF NOT EXISTS listings (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    external_id     VARCHAR(100) UNIQUE NOT NULL,
    url             TEXT NOT NULL,
    title           TEXT,
    description     TEXT,
    property_type   VARCHAR(50),
    listing_type    VARCHAR(50) DEFAULT 'rent',
    city            VARCHAR(50) DEFAULT 'SOFIA',
    neighbourhood   VARCHAR(200),
    price           DECIMAL(12,2), -- price on request allowed, so no NOT NULL
    currency        VARCHAR(50),
    area_sqm        DECIMAL(8,2),
    floor           INTEGER,
    total_floors    INTEGER,
    rooms           INTEGER,
    year_built      INTEGER,
    construction    VARCHAR(50),
    scraped_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    raw_html        TEXT,
    is_active       BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS listing_images (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    listing_id      UUID NOT NULL REFERENCES listings(id) ON DELETE CASCADE, -- foreign key to listings(id)
    image_url       TEXT,
    image_type      VARCHAR(50),
    confidence      DECIMAL(5,4)
);

CREATE TABLE IF NOT EXISTS nlp_features (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    listing_id          UUID UNIQUE NOT NULL REFERENCES listings(id) ON DELETE CASCADE,
    -- 9 nlp_features
    nearby_metro        BOOLEAN,
    nearby_university   BOOLEAN,
    is_furnished        BOOLEAN,
    has_balcony         BOOLEAN,
    heating_type        VARCHAR(50),
    has_roommates       BOOLEAN,
    nearby_supermarket  BOOLEAN,
    nearby_park         BOOLEAN,
    has_parking         BOOLEAN,
    extracted_at        TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);