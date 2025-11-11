import duckdb
#Creating a connection to the Duck DB
con = duckdb.connect("scripts/data/blog.db")

#Creating schema & table if already not exists
con.execute("CREATE SCHEMA IF NOT EXISTS blog_analysis")
con.execute("CREATE TABLE IF NOT EXISTS blog_analysis.votes (Id INTEGER, PostId INTEGER, VoteTypeId INTEGER, CreationDate TIMESTAMP)")


con.execute('TRUNCATE TABLE blog_analysis.votes;')
