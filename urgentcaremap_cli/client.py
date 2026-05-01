"""HTTP client for urgentcaremap.health API."""
from __future__ import annotations
import json
from math import asin, cos, radians, sin, sqrt
from typing import Any, Iterable
from urllib import error, request

API_BASE = "https://urgentcaremap.health/api/v1"
USER_AGENT = "urgentcaremap-cli/1.0.0 (+https://github.com/LorynecOleksandr/urgentcaremap-cli)"


class UrgentCareClient:
    """Client for urgentcaremap.health API.

    Example:
        >>> from urgentcaremap_cli import UrgentCareClient
        >>> client = UrgentCareClient()
        >>> clinics = client.find_clinics("massachusetts", "boston")
        >>> for c in clinics[:3]:
        ...     print(c["name"])
    """

    def __init__(self, base_url: str = API_BASE, timeout: int = 30):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _get(self, path: str) -> Any:
        url = f"{self.base_url}{path}"
        req = request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
        try:
            with request.urlopen(req, timeout=self.timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except error.HTTPError as e:
            raise RuntimeError(f"HTTP {e.code} for {url}: {e.reason}") from e
        except error.URLError as e:
            raise RuntimeError(f"Network error for {url}: {e.reason}") from e

    def get_index(self) -> dict:
        """Get API metadata and endpoint catalog."""
        return self._get("/index.json")

    def get_stats(self) -> dict:
        """Get site-wide aggregate statistics."""
        return self._get("/stats.json")

    def list_states(self) -> list[dict]:
        """List all 50 states + DC with city/clinic counts."""
        return self._get("/states.json")["states"]

    def list_cities(self) -> list[dict]:
        """List all 386 cities with paths and clinic counts."""
        return self._get("/cities.json")["cities"]

    def cities_in_state(self, state: str) -> list[dict]:
        """List cities in a specific state.

        Args:
            state: State slug (e.g., "california", "new-york").
        """
        return self._get(f"/cities/{state}.json")["cities"]

    def list_networks(self) -> list[dict]:
        """List all 93+ urgent care networks/brands."""
        return self._get("/networks.json")["networks"]

    def find_clinics(self, state: str, city: str) -> list[dict]:
        """Get all clinics in a city.

        Args:
            state: State slug (e.g., "massachusetts").
            city: City slug (e.g., "boston").

        Returns:
            List of clinic dicts.
        """
        return self._get(f"/clinics/{state}/{city}.json")["clinics"]

    def find_nearest(self, lat: float, lon: float, state: str, city: str, limit: int = 5) -> list[dict]:
        """Find nearest clinics to lat/lon coordinates within a city.

        Args:
            lat: Latitude.
            lon: Longitude.
            state: State slug.
            city: City slug.
            limit: Max number of results.

        Returns:
            Sorted list of clinics with `distance_km` field added.
        """
        clinics = self.find_clinics(state, city)
        for c in clinics:
            c["distance_km"] = None
            coords = c.get("coordinates")
            if coords and "," in str(coords):
                try:
                    clat, clon = map(float, str(coords).split(","))
                    c["distance_km"] = haversine_km(lat, lon, clat, clon)
                except (ValueError, TypeError):
                    pass
        rated = [c for c in clinics if c["distance_km"] is not None]
        rated.sort(key=lambda x: x["distance_km"])
        return rated[:limit]


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate great-circle distance in kilometers between two points."""
    R = 6371.0
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return 2 * R * asin(sqrt(a))


# ── Module-level convenience functions

_default_client: UrgentCareClient | None = None


def _get_client() -> UrgentCareClient:
    global _default_client
    if _default_client is None:
        _default_client = UrgentCareClient()
    return _default_client


def find_clinics(state: str, city: str) -> list[dict]:
    """Get all clinics in a city. See :class:`UrgentCareClient.find_clinics`."""
    return _get_client().find_clinics(state, city)


def find_nearest(lat: float, lon: float, state: str, city: str, limit: int = 5) -> list[dict]:
    """Find nearest clinics. See :class:`UrgentCareClient.find_nearest`."""
    return _get_client().find_nearest(lat, lon, state, city, limit)


def get_stats() -> dict:
    """Get site-wide stats. See :class:`UrgentCareClient.get_stats`."""
    return _get_client().get_stats()
