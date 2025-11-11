import duckdb
import logging
import os
#Creating a connection to the Duck DB
logging.basicConfig(level=logging.INFO)
db_path = "scripts/data/blog.db"
ingest_file_path = "../uncommitted/votes.jsonl"

#Defining the table level parameters
# Assumption : As it is a vote data, The load strategy for the table is considered Append only or Transactional
# Assumption : ID column is the unique key for the ingested data.
# Assumption : If not, the script will load latest id data based on the CreationDate column.
# Assumption : CreationDate is the timestamp watermark column from the source
target_table = "blog_analysis.votes"
pk = "id"
ts_column = "CreationDate"
con = duckdb.connect(db_path)

#Defining re-usable function to Ingest the data
#The function can be re-used for any table having transaction data with a timestamp column & unique key column
def func_ingest(con, target_table, pk, ts_column, ingest_file_path):
    try:
        if not os.path.exists(ingest_file_path):
            raise FileNotFoundError(f"Ingest file not found: {ingest_file_path}")

        logging.info(f"Checking row count before ingestion...")
        rows_before = con.execute(f"SELECT COUNT(*) FROM {target_table}").fetchone()[0]
        logging.info(f"Row count before ingestion:{rows_before}")

        cols = con.execute(f"PRAGMA table_info({target_table})").fetchdf()
        selected = ", ".join(
            f"CAST({col['name']} AS TIMESTAMP) AS {col['name']}" if col['name'] == ts_column else col['name']
            for _, col in cols.iterrows()
        )
        selected_s = ", ".join(f"s.{col['name']}" for _, col in cols.iterrows())

        logging.info(f"Running ingestion query...")
        con.execute(f"""
            INSERT INTO {target_table}
            SELECT {selected_s}
            FROM (
                SELECT {selected}
                FROM (
                    SELECT *,
                           ROW_NUMBER() OVER (PARTITION BY {pk} ORDER BY {ts_column} DESC) AS rn
                    FROM read_json_auto('{ingest_file_path}')
                )
                WHERE rn = 1
            ) s
            LEFT JOIN {target_table} t
            ON s.{pk} = t.{pk}
            WHERE t.{pk} IS NULL;
        """)

        rows_after = con.execute(f"SELECT COUNT(*) FROM {target_table}").fetchone()[0]
        logging.info(f"Row count after ingestion:{rows_after}")
        logging.info(f"Ingestion complete. Rows inserted: {rows_after - rows_before}")
    except Exception as e:
        logging.error(f"Unexpected error: {e}")
        raise  # Optional: re-raise if you want the script to fail loudly


func_ingest(con,target_table, pk, ts_column, ingest_file_path)
