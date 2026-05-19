import streamlit as st
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(
    page_title="Netflix Dashboard",
    page_icon="🎬",
    layout="wide"
)

# =========================
# CUSTOM STYLING
# =========================
st.markdown("""
<style>
.main {
    background-color: #0f1117;
}
h1, h2, h3 {
    color: white;
}
</style>
""", unsafe_allow_html=True)

# =========================
# DATABASE CONNECTION
# =========================
conn = sqlite3.connect("database/netflix.db")

# =========================
# LOAD DATA
# =========================
df = pd.read_sql("SELECT * FROM netflix", conn)

# =========================
# TITLE
# =========================
st.title("🎬 Netflix Data Analytics Dashboard")

st.markdown("Interactive Netflix analytics system using Python, SQLite, ML & Power BI.")

# =========================
# SIDEBAR FILTERS
# =========================
st.sidebar.header("🎛 Filters")

type_filter = st.sidebar.selectbox(
    "Select Type",
    ["All", "Movie", "TV Show"]
)

#data cleaning
country_list = ["All"] + sorted(list(df["country"].dropna().unique()))

country_filter = st.sidebar.selectbox(
    "Select Country",
    country_list
)

# =========================
# APPLY FILTERS
# =========================
filtered_df = df.copy()

if type_filter != "All":
    filtered_df = filtered_df[filtered_df["type"] == type_filter]

if country_filter != "All":
    filtered_df = filtered_df[filtered_df["country"] == country_filter]

# =========================
# KPI CARDS
# =========================
col1, col2, col3 = st.columns(3)

col1.metric("Total Titles", len(filtered_df))
col2.metric("Total Countries", filtered_df["country"].nunique())
col3.metric("Latest Year", filtered_df["release_year"].max())

# =========================
# DATA PREVIEW
# =========================
st.subheader("📊 Dataset Preview")
st.dataframe(filtered_df.head(10), use_container_width=True)

# =========================
# CHARTS LAYOUT
# =========================
chart1, chart2 = st.columns(2)

# Movies vs TV Shows
with chart1:
    st.subheader("🎬 Movies vs TV Shows")

    type_counts = filtered_df["type"].value_counts()

    fig1, ax1 = plt.subplots()
    ax1.bar(type_counts.index, type_counts.values)
    st.pyplot(fig1)

# Top Countries
with chart2:
    st.subheader("🌍 Top Countries")

    country_counts = filtered_df["country"].value_counts().head(10)

    fig2, ax2 = plt.subplots()
    ax2.bar(country_counts.index, country_counts.values)
    plt.xticks(rotation=45)
    st.pyplot(fig2)

# =========================
# CONTENT GROWTH
# =========================
st.subheader("📈 Content Growth Over Years")

year_counts = filtered_df["release_year"].value_counts().sort_index()

fig3, ax3 = plt.subplots()
ax3.plot(year_counts.index, year_counts.values)
st.pyplot(fig3)

# =========================
# ADD NEW RECORD
# =========================
st.subheader("➕ Add New Netflix Record")

with st.form("add_form"):

    show_id = st.text_input("Show ID")
    type_ = st.selectbox("Type", ["Movie", "TV Show"])
    title = st.text_input("Title")
    country = st.text_input("Country")
    release_year = st.number_input("Release Year", 1900, 2030)
    rating = st.text_input("Rating")
    duration = st.text_input("Duration")
    listed_in = st.text_input("Genre")
    description = st.text_area("Description")

    submit = st.form_submit_button("Add Record")

# =========================
# INSERT DATA
# =========================
if submit:

    conn.execute("""
        INSERT INTO netflix (
            show_id,
            type,
            title,
            country,
            release_year,
            rating,
            duration,
            listed_in,
            description
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        show_id,
        type_,
        title,
        country,
        release_year,
        rating,
        duration,
        listed_in,
        description
    ))

    conn.commit()

    # Reload updated dataset
    updated_df = pd.read_sql("SELECT * FROM netflix", conn)

    # Export updated CSV for Power BI
    updated_df.to_csv("data/netflix_clean.csv", index=False)

    st.success("✅ Record Added Successfully!")
    st.info("🔄 Power BI can now be refreshed.")

# =========================
# CLOSE CONNECTION
# =========================
conn.close()