import streamlit as st
import requests
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Sofia Real Estate", page_icon="🏠", layout="wide")

st.title("🏠 Sofia Real Estate Dashboard")
st.markdown("Live insights from imot.bg rental listings, enriched with NLP and computer vision.")

# Fetch data from API
response = requests.get("http://127.0.0.1:8000/listings/enriched")
listings = response.json()
df = pd.DataFrame(listings)

# Sidebar filters
st.sidebar.header("Filters")
max_price = st.sidebar.slider("Max price (EUR)", 200, 2000, 2000)
min_area = st.sidebar.slider("Min area (sqm)", 20, 200, 20)

# Rooms filter
rooms_options = sorted(df["rooms"].dropna().unique().tolist())
selected_rooms = st.sidebar.multiselect("Rooms", rooms_options, default=rooms_options)

# Neighbourhood filter
neighbourhoods = sorted(df["neighbourhood"].dropna().unique().tolist())
selected_neighbourhoods = st.sidebar.multiselect(
    "Neighbourhoods", neighbourhoods, default=neighbourhoods
)

# More filters
st.sidebar.header("Apartment features")
require_furnished = st.sidebar.checkbox("Furnished only")
require_metro = st.sidebar.checkbox("Near metro")
require_balcony = st.sidebar.checkbox("Has balcony")

heating_options = ["Any"] + sorted([h for h in df["heating_type"].dropna().unique()])
heating_filter = st.sidebar.selectbox("Heating type", heating_options)

# Apply filters
filtered = df[
    (df["price"] <= max_price)
    & (df["area_sqm"] >= min_area)
    & (df["rooms"].isin(selected_rooms))
    & (df["neighbourhood"].isin(selected_neighbourhoods))
]

if require_furnished:
    filtered = filtered[filtered["is_furnished"] == True]
if require_metro:
    filtered = filtered[filtered["nearby_metro"] == True]
if require_balcony:
    filtered = filtered[filtered["has_balcony"] == True]
if heating_filter != "Any":
    filtered = filtered[filtered["heating_type"] == heating_filter]

# Top metrics
col1, col2, col3 = st.columns(3)
col1.metric("Total listings", len(filtered))
col2.metric("Avg price (EUR)", f"{filtered['price'].mean():.0f}")
col3.metric("Avg area (sqm)", f"{filtered['area_sqm'].mean():.0f}")

# Show data
st.subheader("Filtered listings")
st.dataframe(
    filtered[["neighbourhood", "price", "area_sqm", "rooms", "floor", "url"]],
    use_container_width=True,
    column_config={
        "url": st.column_config.LinkColumn("Listing", display_text="View on imot.bg")
    }
)

# Chart: average price per neighbourhood
st.subheader("📊 Average price by neighbourhood")
avg_price = filtered.groupby("neighbourhood")["price"].mean().round(0).sort_values(ascending=False).reset_index()

fig = px.bar(
    avg_price,
    x="neighbourhood",
    y="price",
    labels={"neighbourhood": "Neighbourhood", "price": "Avg Price (EUR)"},
)
fig.update_yaxes(rangemode="tozero")  # ensures axis starts at 0, no negatives
fig.update_traces(marker_color="#36ADA3")

st.plotly_chart(fig, use_container_width=True)

# Show photos for selected listing
st.subheader("🖼️ View listing photos")

if len(filtered) > 0:
    # Let user pick a listing
    listing_options = filtered.apply(
        lambda row: f"{row['neighbourhood']} - {row['price']} EUR ({row['area_sqm']} sqm)",
        axis=1
    ).tolist()
    
    selected_idx = st.selectbox("Select a listing", range(len(filtered)), format_func=lambda i: listing_options[i])
    selected_listing = filtered.iloc[selected_idx]
    
    # Fetch images for this listing
    img_response = requests.get(f"http://127.0.0.1:8000/listings/{selected_listing['id']}/images")
    images = img_response.json()
    
if images:
    cols = st.columns(3)
    for i, img in enumerate(images[:9]):
        with cols[i % 3]:
            local_path = f"../data/images/{img['id']}.jpg"
            try:
                st.image(
                    local_path, 
                    caption=img.get("image_type") or "photo",
                    use_container_width=True
                )
            except Exception:
                st.write("Image unavailable")
else:
    st.write("No photos available for this listing.")