import os
import pytest
from pyspark.sql import SparkSession
from spark.services.pipeline import OrbitalSparkPipeline

@pytest.fixture(scope="session")
def spark():
    """Fixture for creating a SparkSession to use across tests."""
    spark_session = SparkSession.builder \
        .appName("DietCode-STM-Tests") \
        .master("local[*]") \
        .getOrCreate()
    yield spark_session
    spark_session.stop()

@pytest.fixture(scope="session")
def demo_data_path():
    """Path to the test demo dataset."""
    return os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'demo_orbitals.json')

def test_pipeline_execution(spark, demo_data_path):
    """Tests the full pipeline execution including validation, deduplication, and pair generation."""
    pipeline = OrbitalSparkPipeline(spark_session=spark)
    
    # Process the dataset
    candidates = pipeline.process(demo_data_path, format="json")
    
    stats = pipeline.get_statistics()
    
    # Check statistics
    assert stats["input_objects"] == 5  # We have 5 entries in the JSON (4 valid + 1 duplicate + 1 invalid schema)
    assert stats["valid_objects"] == 4  # 4 entries have ID and TLEs
    assert stats["invalid_objects"] == 1
    assert stats["after_deduplication"] == 3  # ID 10001, 10002, 10003
    assert stats["duplicates_removed"] == 1
    
    # Possible naive pairs for 3 objects is 3 * 2 / 2 = 3
    assert stats["possible_naive_pairs"] == 3
    
    # Check candidates
    # Object A (10001) and Object B (10002) both have mean motion ~15.5 revs/day (bucket 15)
    # Object C (10003) has mean motion ~14.0 revs/day (bucket 14)
    # So A and B should form a candidate pair, but neither should pair with C.
    assert stats["candidate_pairs"] == 1
    
    cand_list = candidates.collect()
    assert len(cand_list) == 1
    
    pair = cand_list[0]
    # Enforces a < b
    assert pair["object_a"] == "10001"
    assert pair["object_b"] == "10002"
    
    assert stats["reduction_percentage"] > 0
    assert "processing_time_seconds" in stats
