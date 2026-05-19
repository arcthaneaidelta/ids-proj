import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
import numpy as np

# =========================
# STEP 1: CONNECT DATABASE
# =========================
conn = sqlite3.connect("database/netflix.db")

# Load full dataset for Power BI export
df_full = pd.read_sql("SELECT * FROM netflix", conn)

# =========================
# STEP 2: MOVIES vs TV SHOWS
# =========================
query_type = """
SELECT type, COUNT(*) as count
FROM netflix
GROUP BY type
"""
df_type = pd.read_sql(query_type, conn)
print("\nMovies vs TV Shows:")
print(df_type)

# =========================
# STEP 3: TOP COUNTRIES
# =========================
query_country = """
SELECT country, COUNT(*) as count
FROM netflix
GROUP BY country
ORDER BY count DESC
LIMIT 10
"""
df_country = pd.read_sql(query_country, conn)
print("\nTop Countries:")
print(df_country)

# =========================
# STEP 4: TOP GENRES
# =========================
query_genre = """
SELECT listed_in, COUNT(*) as count
FROM netflix
GROUP BY listed_in
ORDER BY count DESC
LIMIT 10
"""
df_genre = pd.read_sql(query_genre, conn)
print("\nTop Genres:")
print(df_genre)

# =========================
# STEP 5: CONTENT GROWTH BY YEAR
# =========================
query_year = """
SELECT release_year, COUNT(*) as count
FROM netflix
GROUP BY release_year
ORDER BY release_year
"""
df_year = pd.read_sql(query_year, conn)
print("\nContent Growth by Year:")
print(df_year)

# =========================
# STEP 6: ML MODEL TRAINING
# =========================

X = df_year[['release_year']]
y = df_year['count']

model = LinearRegression()
model.fit(X, y)

# Predict future years
future_years = np.array([[2025], [2026], [2027]])
predictions = model.predict(future_years)

print("\nPredictions:")
for year, pred in zip(future_years.flatten(), predictions):
    print(f"{year}: {int(pred)} titles")

# =========================
# STEP 7: VISUALIZATION
# =========================

# Movies vs TV Shows
plt.figure()
plt.bar(df_type['type'], df_type['count'])
plt.title("Movies vs TV Shows on Netflix")
plt.show()

# Top Countries
plt.figure(figsize=(10,5))
plt.bar(df_country['country'], df_country['count'])
plt.xticks(rotation=45)
plt.title("Top Countries")
plt.show()

# Growth Over Years
plt.figure()
plt.plot(df_year['release_year'], df_year['count'], label="Actual Data")

# Regression line
plt.plot(df_year['release_year'], model.predict(X), label="ML Prediction", linestyle="--")

plt.title("Netflix Content Growth + Prediction")
plt.legend()
plt.show()

# =========================
# STEP 8: EXPORT FOR POWER BI
# =========================
df_full.to_csv("data/netflix_clean.csv", index=False)
print("\nExported for Power BI successfully!")

# =========================
# CLOSE CONNECTION
# =========================
conn.close()