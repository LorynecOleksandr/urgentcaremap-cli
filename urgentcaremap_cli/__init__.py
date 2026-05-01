"""urgentcaremap — Python CLI and library for the urgentcaremap.health API.

Free public API for 8,500+ US urgent care clinics across 386 cities.

Source: https://urgentcaremap.health
Docs:   https://urgentcaremap.health/developers/
License: MIT (code), CC-BY-4.0 (data)
"""

__version__ = "1.0.0"
__author__ = "Oleksandr Lorynec"
__url__ = "https://urgentcaremap.health"

from .client import UrgentCareClient, find_clinics, find_nearest, get_stats

__all__ = ["UrgentCareClient", "find_clinics", "find_nearest", "get_stats"]
