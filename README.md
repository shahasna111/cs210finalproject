# CS 210 Final Project: Movie Ratings Analysis
**Author:** Shaha Ajmal | **NetID:** sna111 | **Spring 2026**

## Overview
This project analyzes movie rating patterns using the MovieLens dataset.
It explores how genres, popularity, and time affect user ratings using
Python, Pandas, SQLite, and Matplotlib/Seaborn.

## Research Questions
1. Do certain genres receive higher average ratings?
2. Which movies attract the most ratings, and does popularity equal quality?
3. Have average ratings changed over time?

## Project Structure
```
├── analysis.py          # Main analysis script
├── output/
│   ├── movies.csv       # Movie data
│   ├── ratings.csv      # Ratings data
│   ├── movielens.db     # SQLite database
│   ├── fig1_avg_rating_by_genre.png
│   ├── fig2_most_rated_movies.png
│   ├── fig3_highest_rated_movies.png
│   ├── fig4_ratings_over_time.png
│   └── fig5_rating_distribution.png
└── README.md
```

## How to Run
```bash
pip install -r requirements.txt
python analysis.py
```

All figures will be saved to the `output/` folder.
The SQLite database `movielens.db` will also be created there.

## Dataset
MovieLens dataset from GroupLens Research, University of Minnesota.
https://grouplens.org/datasets/movielens/

Citation: Harper, F. M., & Konstan, J. A. (2015). The MovieLens Datasets:
History and Context. ACM Transactions on Interactive Intelligent Systems, 5(4).
