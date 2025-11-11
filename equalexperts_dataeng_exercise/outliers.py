import duckdb
#Creating a connection to the Duck DB
con = duckdb.connect("scripts/data/blog.db")


con.execute("""
    CREATE OR REPLACE VIEW blog_analysis.outlier_weeks AS
    WITH weekly_votes AS (
        SELECT
            EXTRACT(YEAR FROM CreationDate) AS year,
            EXTRACT(WEEK FROM CreationDate) AS week,
            COUNT(*) AS vote_count
        FROM blog_analysis.votes
        GROUP BY year, week
    ),
    mean_votes AS (
        SELECT AVG(vote_count) AS avg_votes
        FROM weekly_votes
    )
    SELECT
        w.year,
        w.week as week_number,
        w.vote_count as number_of_votes
    FROM weekly_votes w
    JOIN mean_votes m ON 1=1
    WHERE ABS(1 - w.vote_count/ m.avg_votes) > 0.2;
""")

df_view = con.execute("""
    SELECT * from blog_analysis.outlier_weeks
""").fetchdf()

print(df_view)


