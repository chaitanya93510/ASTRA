import pyspark.sql.functions as F
from pyspark.sql import SparkSession
from pyspark.sql.types import FloatType
from spark.schemas.orbital import raw_orbital_schema

class OrbitalSparkPipeline:
    def __init__(self, spark_session: SparkSession = None):
        if spark_session:
            self.spark = spark_session
        else:
            self.spark = SparkSession.builder \
                .appName("DietCode-STM-Phase2") \
                .master("local[*]") \
                .config("spark.driver.memory", "2g") \
                .getOrCreate()
                
        self.stats = {}

    def load_dataset(self, path: str, format: str = "json"):
        """Loads the raw dataset."""
        if format == "json":
            df = self.spark.read.option("multiline", "true").schema(raw_orbital_schema).json(path)
        else:
            df = self.spark.read.schema(raw_orbital_schema).format(format).load(path)
        
        self.stats["input_objects"] = df.count()
        return df

    def validate(self, df):
        """Filters out invalid records that lack essential fields."""
        # A valid object must have object_id, tle_line_1, and tle_line_2
        valid_df = df.filter(
            F.col("object_id").isNotNull() & 
            F.col("tle_line_1").isNotNull() & 
            F.col("tle_line_2").isNotNull()
        )
        self.stats["valid_objects"] = valid_df.count()
        self.stats["invalid_objects"] = self.stats["input_objects"] - self.stats["valid_objects"]
        return valid_df

    def deduplicate(self, df):
        """Removes duplicate objects based on object_id."""
        dedup_df = df.dropDuplicates(["object_id"])
        self.stats["after_deduplication"] = dedup_df.count()
        self.stats["duplicates_removed"] = self.stats["valid_objects"] - self.stats["after_deduplication"]
        return dedup_df

    def filter_objects(self, df):
        """
        Applies a coarse filter to bucket objects.
        For this prototype, we extract the mean motion from TLE line 2 (chars 53-63)
        and use it to create an 'orbital_bucket'. Objects in the same bucket are candidates.
        """
        # TLE line 2 mean motion is typically from index 52 to 63
        df_with_features = df.withColumn(
            "mean_motion_str", F.substring(F.col("tle_line_2"), 53, 11)
        ).withColumn(
            "mean_motion", F.col("mean_motion_str").cast(FloatType())
        )
        
        # Create a bucket (e.g., bin size of 1.0 revs/day)
        # Objects with similar mean motion have similar semi-major axis (altitude)
        filtered_df = df_with_features.withColumn(
            "orbital_bucket", F.floor(F.col("mean_motion"))
        )
        
        self.stats["objects_after_filtering"] = filtered_df.count()
        return filtered_df

    def generate_candidates(self, df):
        """
        Generates candidate pairs by joining on the orbital_bucket.
        Avoids self-pairs and reverse duplicates by enforcing id1 < id2.
        """
        n = self.stats.get("after_deduplication", 0)
        self.stats["possible_naive_pairs"] = (n * (n - 1)) // 2 if n > 1 else 0

        df_a = df.select(
            F.col("object_id").alias("object_a"),
            F.col("epoch").alias("epoch_a"),
            F.col("orbital_bucket").alias("bucket_a")
        )
        
        df_b = df.select(
            F.col("object_id").alias("object_b"),
            F.col("epoch").alias("epoch_b"),
            F.col("orbital_bucket").alias("bucket_b")
        )
        
        # Join on bucket and enforce a < b to avoid A-A and B-A
        candidates = df_a.join(
            df_b,
            (df_a.bucket_a == df_b.bucket_b) & (df_a.object_a < df_b.object_b)
        ).withColumn(
            "candidate_reason", F.lit("Same mean-motion bucket")
        ).drop("bucket_a", "bucket_b")
        
        self.stats["candidate_pairs"] = candidates.count()
        
        if self.stats["possible_naive_pairs"] > 0:
            reduction = (1 - (self.stats["candidate_pairs"] / self.stats["possible_naive_pairs"])) * 100
        else:
            reduction = 0.0
            
        self.stats["reduction_percentage"] = round(reduction, 4)
        
        return candidates

    def get_statistics(self):
        """Returns the calculated statistics."""
        return self.stats

    def process(self, path: str, format: str = "json"):
        import time
        start_time = time.time()
        
        df = self.load_dataset(path, format)
        df = self.validate(df)
        df = self.deduplicate(df)
        df = self.filter_objects(df)
        candidates = self.generate_candidates(df)
        
        self.stats["processing_time_seconds"] = round(time.time() - start_time, 4)
        
        return candidates

    def stop(self):
        self.spark.stop()
