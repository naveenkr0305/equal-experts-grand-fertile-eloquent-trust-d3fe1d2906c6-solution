import duckdb
import os

# Make sure the folder exists
# os.makedirs("data", exist_ok=True)


# Connect to DuckDB — this will create blog.db if it doesn't exist
con = duckdb.connect("data/blog.db")
print(con.execute("SHOW TABLES").fetchall())

print(con.execute("SELECT Id, PostId, VoteTypeId, CreationDate FROM read_json_auto('/uncommitted/votes.jsonl')").fetchall())
# # Create schema and table to verify
# con.execute("CREATE SCHEMA IF NOT EXISTS blog_analysis")
# con.execute("CREATE TABLE IF NOT EXISTS blog_analysis.votes (Id INTEGER, PostId INTEGER, VoteTypeId INTEGER, CreationDate TIMESTAMP)")
#
# print("DuckDB file created and connected successfully.")
