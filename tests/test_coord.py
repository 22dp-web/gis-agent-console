import pytest
from coord import gcj02_to_wgs84, wgs84_to_gcj02, haversine

CD = [(104.065891, 30.657141),(104.056819, 30.662231),(104.04, 30.64)]


def test_roundtrip():
    for lng, lat in CD:
       b_lng, b_lat = wgs84_to_gcj02(*gcj02_to_wgs84(lng, lat))
       assert abs(b_lng - lng) < 1e-6
       assert abs(b_lat - lat) < 1e-6

def test_offset_magnitude():
    for lng, lat in CD:
        d = haversine(lng, lat, *gcj02_to_wgs84(lng, lat))
        assert 300 < d < 450, f"偏移 {d:.0f}m 不合理"

def test_outside_china_untouched():
    assert gcj02_to_wgs84(139.7, 35.6) == (139.7, 35.6)
    assert wgs84_to_gcj02(-122.4, 37.8) == (-122.4, 37.8)

def test_known_reference():
    """对拍：成都这个点 GCJ→WGS 的确定输出（值由算法算出，容差 50m）"""
    lng, lat = gcj02_to_wgs84(104.065891, 30.657141)
    assert abs(lng - 104.063383) < 0.0005
    assert abs(lat - 30.659563) < 0.0005