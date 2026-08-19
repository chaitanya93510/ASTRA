import pytest
from datetime import datetime, timezone, timedelta
from backend.app.schemas.orbital import TLEModel
from backend.app.services.conjunction import analyze_conjunction

# Example valid ISS TLE
ISS_LINE1 = "1 25544U 98067A   20316.41783333  .00000000  00000-0  00000-0 0  9997"
ISS_LINE2 = "2 25544  51.6430  92.5110 0005770 125.7580 345.5460 15.48970000 13350"

# Synthetic debris TLE (slightly different mean anomaly to ensure a close approach)
# This will be very close to ISS but drift slightly over time.
DEBRIS_LINE1 = "1 99999U 98067B   20316.41783333  .00000000  00000-0  00000-0 0  9997"
DEBRIS_LINE2 = "2 99999  51.6430  92.5110 0005770 125.7580 345.5560 15.48970000 13350"

def test_analyze_conjunction_basic():
    tle_a = TLEModel(line1=ISS_LINE1, line2=ISS_LINE2, object_id="ISS")
    tle_b = TLEModel(line1=DEBRIS_LINE1, line2=DEBRIS_LINE2, object_id="Debris")
    
    start_time = datetime(2020, 11, 11, 12, 0, 0, tzinfo=timezone.utc)
    end_time = datetime(2020, 11, 11, 13, 0, 0, tzinfo=timezone.utc)
    
    result = analyze_conjunction(tle_a, tle_b, start_time, end_time)
    
    assert result.object_a == "ISS"
    assert result.object_b == "Debris"
    assert result.miss_distance >= 0.0
    assert result.relative_velocity >= 0.0
    assert start_time <= result.tca <= end_time

def test_analyze_conjunction_identical_objects():
    tle_a = TLEModel(line1=ISS_LINE1, line2=ISS_LINE2, object_id="ISS")
    
    start_time = datetime(2020, 11, 11, 12, 0, 0, tzinfo=timezone.utc)
    end_time = datetime(2020, 11, 11, 12, 10, 0, tzinfo=timezone.utc)
    
    result = analyze_conjunction(tle_a, tle_a, start_time, end_time)
    
    # Identical objects should have a miss distance near 0.0
    assert result.miss_distance < 1e-5
    assert result.relative_velocity < 1e-5

def test_analyze_conjunction_invalid_window():
    tle_a = TLEModel(line1=ISS_LINE1, line2=ISS_LINE2, object_id="ISS")
    
    start_time = datetime(2020, 11, 11, 12, 0, 0, tzinfo=timezone.utc)
    end_time = datetime(2020, 11, 11, 11, 0, 0, tzinfo=timezone.utc)  # Before start_time
    
    with pytest.raises(ValueError):
        analyze_conjunction(tle_a, tle_a, start_time, end_time)
