import duckdb

#
# for endpoint in ("laps", "intervals", "car_data_colapinto"):
#     path = f"data/raw/{endpoint}.json"
#     result = duckdb.query(f"""
#         SELECT
#             '{endpoint}' AS endpoint,
#             count(*) AS rows,
#             count(DISTINCT driver_number) AS drivers
#         FROM read_json_auto('{path}')
#     """)
#
#     result.show()

temp_result_laps = duckdb.query("""
    SELECT COUNT(*) FROM read_json_auto('data/raw/laps.json')
    WHERE is_pit_out_lap = true
    """)
temp_result_intervals = duckdb.query("""
    SELECT COUNT(*) FROM read_json_auto('data/raw/intervals.json')
    WHERE interval IS NULL
    """)
temp_result_colapinto = duckdb.query("""
    SELECT COUNT(*) FROM read_json_auto('data/raw/car_data_colapinto.json')
    """)

temp_result_laps.show()
temp_result_intervals.show()
temp_result_colapinto.show()
