"""Basic tests for urgentcaremap_cli.client (live API).

Run with: python -m pytest tests/
"""
import pytest
from urgentcaremap_cli import UrgentCareClient
from urgentcaremap_cli.client import haversine_km


def test_haversine():
    """NYC to LA is ~3935 km."""
    nyc = (40.7128, -74.0060)
    la = (34.0522, -118.2437)
    d = haversine_km(*nyc, *la)
    assert 3900 < d < 4000


def test_haversine_zero():
    """Same point should be 0 km."""
    assert haversine_km(40.7, -74.0, 40.7, -74.0) < 0.01


@pytest.mark.network
def test_get_index():
    """API root metadata loads."""
    client = UrgentCareClient()
    idx = client.get_index()
    assert idx["version"] == "v1"
    assert "endpoints" in idx


@pytest.mark.network
def test_get_stats():
    """Site stats load and have expected fields."""
    client = UrgentCareClient()
    stats = client.get_stats()
    assert "coverage" in stats
    assert stats["coverage"]["total_clinics"] > 5000


@pytest.mark.network
def test_find_clinics_boston():
    """Boston should have 50+ clinics."""
    client = UrgentCareClient()
    clinics = client.find_clinics("massachusetts", "boston")
    assert len(clinics) > 50
    assert all("name" in c for c in clinics)


@pytest.mark.network
def test_find_nearest():
    """Nearest to Fenway should return sorted by distance."""
    client = UrgentCareClient()
    nearest = client.find_nearest(42.3467, -71.0972, "massachusetts", "boston", limit=3)
    assert len(nearest) <= 3
    distances = [c["distance_km"] for c in nearest]
    assert distances == sorted(distances)
