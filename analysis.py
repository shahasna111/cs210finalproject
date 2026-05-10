ß"""
CS 210 Final Project: Movie Ratings Analysis
Author: Shaha Ajmal
Dataset: MovieLens (simulated representative sample)
"""

import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
import seaborn as sns
import numpy as np
from datetime import datetime, timedelta
import random
import os

random.seed(42)
np.random.seed(42)

os.makedirs("output", exist_ok=True)

# ─────────────────────────────────────────────
# 1. Generate Representative MovieLens Dataset
# ─────────────────────────────────────────────

genres_list = ["Action", "Comedy", "Drama", "Horror", "Romance",
               "Sci-Fi", "Thriller", "Animation", "Documentary", "Fantasy"]

genre_bias = {
    "Action": 3.6, "Comedy": 3.5, "Drama": 3.9, "Horror": 3.2,
    "Romance": 3.4, "Sci-Fi": 3.7, "Thriller": 3.8,
    "Animation": 3.8, "Documentary": 4.0, "Fantasy": 3.6
}

movies_raw = [
    (1, "Toy Story (1995)", "Animation|Comedy"),
    (2, "Jumanji (1995)", "Action|Fantasy"),
    (3, "The Shawshank Redemption (1994)", "Drama"),
    (4, "Schindler's List (1993)", "Drama"),
    (5, "Pulp Fiction (1994)", "Thriller"),
    (6, "The Silence of the Lambs (1991)", "Thriller|Horror"),
    (7, "Forrest Gump (1994)", "Drama|Romance"),
    (8, "The Matrix (1999)", "Action|Sci-Fi"),
    (9, "Goodfellas (1990)", "Drama|Thriller"),
    (10, "Se7en (1995)", "Thriller|Horror"),
    (11, "The Lion King (1994)", "Animation|Fantasy"),
    (12, "Titanic (1997)", "Drama|Romance"),
    (13, "Braveheart (1995)", "Action|Drama"),
    (14, "The Usual Suspects (1995)", "Thriller"),
    (15, "Clueless (1995)", "Comedy|Romance"),
    (16, "Ace Ventura (1994)", "Comedy"),
    (17, "Independence Day (1996)", "Action|Sci-Fi"),
    (18, "Fargo (1996)", "Drama|Thriller"),
    (19, "Scream (1996)", "Horror|Thriller"),
    (20, "Men in Black (1997)", "Action|Comedy|Sci-Fi"),
    (21, "Good Will Hunting (1997)", "Drama"),
    (22, "As Good as It Gets (1997)", "Comedy|Drama|Romance"),
    (23, "Amistad (1997)", "Drama|Documentary"),
    (24, "Deep Impact (1998)", "Action|Sci-Fi"),
    (25, "The Truman Show (1998)", "Drama|Sci-Fi"),
    (26, "Saving Private Ryan (1998)", "Action|Drama"),
    (27, "American History X (1998)", "Drama"),
    (28, "The Big Lebowski (1998)", "Comedy"),
    (29, "The Sixth Sense (1999)", "Horror|Thriller"),
    (30, "American Beauty (1999)", "Drama"),
    (31, "Fight Club (1999)", "Drama|Thriller"),
    (32, "The Green Mile (1999)", "Drama|Fantasy"),
    (33, "Gladiator (2000)", "Action|Drama"),
    (34, "Memento (2000)", "Thriller"),
    (35, "Cast Away (2000)", "Drama"),
    (36, "Shrek (2001)", "Animation|Comedy|Fantasy"),
    (37, "Monsters, Inc. (2001)", "Animation|Comedy"),
    (38, "A Beautiful Mind (2001)", "Drama"),
    (39, "The Lord of the Rings: FOTR (2001)", "Action|Fantasy"),
    (40, "Harry Potter (2001)", "Fantasy"),
    (41, "Spider-Man (2002)", "Action|Sci-Fi"),
    (42, "Catch Me If You Can (2002)", "Drama|Thriller"),
    (43, "Minority Report (2002)", "Action|Sci-Fi|Thriller"),
    (44, "Finding Nemo (2003)", "Animation|Comedy"),
    (45, "Pirates of the Caribbean (2003)", "Action|Fantasy"),
    (46, "Lost in Translation (2003)", "Drama|Romance"),
    (47, "Mystic River (2003)", "Drama|Thriller"),
    (48, "Eternal Sunshine (2004)", "Drama|Romance|Sci-Fi"),
    (49, "The Incredibles (2004)", "Animation|Action"),
    (50, "Sideways (2004)", "Comedy|Drama|Romance"),
]

movies_df = pd.DataFrame(movies_raw, columns=["movieId", "title", "genres"])

# Generate ratings
ratings_data = []
n_users = 200
base_date = datetime(2000, 1, 1)

for user_id in range(1, n_users + 1):
    n_rated = random.randint(10, 40)
    movies_rated = random.sample(range(len(movies_df)), min(n_rated, len(movies_df)))
    user_bias = np.random.normal(0, 0.3)
    for idx in movies_rated:
        movie = movies_df.iloc[idx]
        primary_genre = movie["genres"].split("|")[0]
        base = genre_bias.get(primary_genre, 3.5)
        raw = base + user_bias + np.random.normal(0, 0.5)
        rating = round(min(5.0, max(0.5, round(raw * 2) / 2)), 1)
        ts = base_date + timedelta(days=random.randint(0, 365*9))
        ratings_data.append((user_id, movie["movieId"], rating, int(ts.timestamp())))

ratings_df = pd.DataFrame(ratings_data, columns=["userId", "movieId", "rating", "timestamp"])
ratings_df["date"] = pd.to_datetime(ratings_df["timestamp"], unit="s")
ratings_df["year"] = ratings_df["date"].dt.year

# Save CSVs
movies_df.to_csv("output/movies.csv", index=False)
ratings_df[["userId","movieId","rating","timestamp"]].to_csv("output/ratings.csv", index=False)

print(f"Dataset: {len(movies_df)} movies, {len(ratings_df)} ratings, {ratings_df['userId'].nunique()} users")

# ─────────────────────────────────────────────
# 2. Load into SQLite
# ─────────────────────────────────────────────

conn = sqlite3.connect("output/movielens.db")
movies_df.to_sql("movies", conn, if_exists="replace", index=False)
ratings_df[["userId","movieId","rating","timestamp"]].to_sql("ratings", conn, if_exists="replace", index=False)
print("Data loaded into SQLite database.")

# ─────────────────────────────────────────────
# 3. Analysis via SQL + Pandas
# ─────────────────────────────────────────────

# Query 1: Average rating per genre
genre_rows = []
for _, row in movies_df.iterrows():
    for g in row["genres"].split("|"):
        genre_rows.append({"movieId": row["movieId"], "genre": g})
genre_map = pd.DataFrame(genre_rows)
merged = ratings_df.merge(genre_map, on="movieId")
genre_stats = merged.groupby("genre")["rating"].agg(["mean","count"]).reset_index()
genre_stats.columns = ["genre", "avg_rating", "num_ratings"]
genre_stats = genre_stats[genre_stats["num_ratings"] >= 20].sort_values("avg_rating", ascending=False)

# Query 2: Top 10 most rated movies
top_rated_count = (ratings_df.groupby("movieId")
    .agg(num_ratings=("rating","count"), avg_rating=("rating","mean"))
    .reset_index()
    .merge(movies_df[["movieId","title"]], on="movieId")
    .sort_values("num_ratings", ascending=False)
    .head(10))

# Query 3: Top 10 highest rated movies (min 15 ratings)
top_by_avg = (ratings_df.groupby("movieId")
    .agg(num_ratings=("rating","count"), avg_rating=("rating","mean"))
    .reset_index()
    .query("num_ratings >= 15")
    .merge(movies_df[["movieId","title"]], on="movieId")
    .sort_values("avg_rating", ascending=False)
    .head(10))

# Query 4: Ratings over time
yearly = ratings_df.groupby("year")["rating"].agg(["mean","count"]).reset_index()
yearly.columns = ["year","avg_rating","num_ratings"]

# ─────────────────────────────────────────────
# 4. Visualizations
# ─────────────────────────────────────────────

sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams["figure.dpi"] = 150

# Fig 1: Average Rating by Genre
fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.barh(genre_stats["genre"], genre_stats["avg_rating"],
               color=sns.color_palette("Blues_d", len(genre_stats)))
ax.set_xlabel("Average Rating", fontsize=13)
ax.set_title("Average Movie Rating by Genre", fontsize=15, fontweight="bold")
ax.set_xlim(2.5, 5.0)
for bar, val in zip(bars, genre_stats["avg_rating"]):
    ax.text(val + 0.02, bar.get_y() + bar.get_height()/2,
            f"{val:.2f}", va="center", fontsize=10)
plt.tight_layout()
plt.savefig("output/fig1_avg_rating_by_genre.png")
plt.close()
print("Saved fig1")

# Fig 2: Top 10 Most Rated Movies
fig, ax = plt.subplots(figsize=(11, 6))
short_titles = [t[:35]+"…" if len(t)>35 else t for t in top_rated_count["title"]]
bars = ax.barh(short_titles, top_rated_count["num_ratings"],
               color=sns.color_palette("Greens_d", 10))
ax.set_xlabel("Number of Ratings", fontsize=13)
ax.set_title("Top 10 Most Rated Movies", fontsize=15, fontweight="bold")
for bar, val in zip(bars, top_rated_count["num_ratings"]):
    ax.text(val + 0.3, bar.get_y() + bar.get_height()/2,
            str(val), va="center", fontsize=10)
plt.tight_layout()
plt.savefig("output/fig2_most_rated_movies.png")
plt.close()
print("Saved fig2")

# Fig 3: Top 10 Highest Rated Movies
fig, ax = plt.subplots(figsize=(11, 6))
short_titles2 = [t[:35]+"…" if len(t)>35 else t for t in top_by_avg["title"]]
bars = ax.barh(short_titles2, top_by_avg["avg_rating"],
               color=sns.color_palette("Oranges_d", 10))
ax.set_xlabel("Average Rating", fontsize=13)
ax.set_title("Top 10 Highest Rated Movies (min. 15 ratings)", fontsize=15, fontweight="bold")
ax.set_xlim(3.0, 5.0)
for bar, val in zip(bars, top_by_avg["avg_rating"]):
    ax.text(val + 0.01, bar.get_y() + bar.get_height()/2,
            f"{val:.2f}", va="center", fontsize=10)
plt.tight_layout()
plt.savefig("output/fig3_highest_rated_movies.png")
plt.close()
print("Saved fig3")

# Fig 4: Ratings Over Time
fig, ax1 = plt.subplots(figsize=(10, 5))
ax2 = ax1.twinx()
ax1.plot(yearly["year"], yearly["avg_rating"], color="#2196F3", marker="o", linewidth=2, label="Avg Rating")
ax2.bar(yearly["year"], yearly["num_ratings"], alpha=0.3, color="#FF9800", label="# Ratings")
ax1.set_xlabel("Year", fontsize=13)
ax1.set_ylabel("Average Rating", color="#2196F3", fontsize=12)
ax2.set_ylabel("Number of Ratings", color="#FF9800", fontsize=12)
ax1.set_title("Movie Ratings Over Time (2000–2008)", fontsize=15, fontweight="bold")
ax1.set_ylim(2.5, 5.0)
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1+lines2, labels1+labels2, loc="upper left")
plt.tight_layout()
plt.savefig("output/fig4_ratings_over_time.png")
plt.close()
print("Saved fig4")

# Fig 5: Rating Distribution
fig, ax = plt.subplots(figsize=(8, 5))
rating_counts = ratings_df["rating"].value_counts().sort_index()
ax.bar(rating_counts.index, rating_counts.values,
       width=0.4, color=sns.color_palette("viridis", len(rating_counts)))
ax.set_xlabel("Rating", fontsize=13)
ax.set_ylabel("Count", fontsize=13)
ax.set_title("Distribution of Movie Ratings", fontsize=15, fontweight="bold")
plt.tight_layout()
plt.savefig("output/fig5_rating_distribution.png")
plt.close()
print("Saved fig5")

# ─────────────────────────────────────────────
# 5. Print Summary Stats
# ─────────────────────────────────────────────

print("\n=== SUMMARY STATISTICS ===")
print(f"Total ratings: {len(ratings_df)}")
print(f"Total movies:  {len(movies_df)}")
print(f"Total users:   {ratings_df['userId'].nunique()}")
print(f"Avg rating:    {ratings_df['rating'].mean():.3f}")
print(f"Std deviation: {ratings_df['rating'].std():.3f}")
print(f"\nTop genre by avg rating:\n{genre_stats.head(3).to_string(index=False)}")
print(f"\nTop 5 most rated movies:\n{top_rated_count[['title','num_ratings','avg_rating']].head(5).to_string(index=False)}")
print("\nAll figures saved to output/")
conn.close()
