from pyspark.sql.types import StructType, StructField, StringType

# Schema for the raw incoming data (e.g., from JSON or CSV)
raw_orbital_schema = StructType([
    StructField("object_id", StringType(), True),
    StructField("name", StringType(), True),
    StructField("object_type", StringType(), True),
    StructField("tle_line_1", StringType(), True),
    StructField("tle_line_2", StringType(), True),
    StructField("epoch", StringType(), True)
])

# Normalized Spark Data (can be the same as raw for now, but explicitly separated)
normalized_orbital_schema = StructType([
    StructField("object_id", StringType(), False),
    StructField("name", StringType(), True),
    StructField("object_type", StringType(), True),
    StructField("tle_line_1", StringType(), False),
    StructField("tle_line_2", StringType(), False),
    StructField("epoch", StringType(), False)
])
