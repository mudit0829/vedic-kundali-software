# Vedic Kundali Software Configuration
# Parashara Hora Shastra Based Settings

# Astrological Calculation Settings
AYANAMSA_MODE = "LAHIRI"  # Options: LAHIRI, RAMAN, KP, etc.
HOUSE_SYSTEM = "PLACIDUS"  # Options: PLACIDUS, EQUAL, KOCH, etc.
COORDINATE_SYSTEM = "SIDEREAL"  # Always use SIDEREAL for Vedic

# Chart Display Settings
CHART_STYLE = "NORTH_INDIAN"  # Options: NORTH_INDIAN, SOUTH_INDIAN
PLANET_ABBREVIATIONS = {
    "Sun": "Su",
    "Moon": "Mo", 
    "Mars": "Ma",
    "Mercury": "Me",
    "Jupiter": "Ju",
    "Venus": "Ve",
    "Saturn": "Sa",
    "Rahu": "Ra",
    "Ketu": "Ke"
}

# Prediction Settings
ENABLE_YOGAS = True
ENABLE_DASHA = True
ENABLE_TRANSITS = False  # Future feature
ENABLE_REMEDIES = False  # Future feature

# Application Settings
DEBUG_MODE = True
PORT = 5000
HOST = "localhost"

# Ephemeris Settings
EPHEMERIS_PATH = "."  # Directory containing ephemeris files
USE_COMPRESSED_EPHEMERIS = True

# Default Locations for Quick Selection
DEFAULT_LOCATIONS = {
    "Kanpur": {"lat": 26.4499, "lon": 80.3319, "tz": "+05:30"},
    "Delhi": {"lat": 28.6139, "lon": 77.2090, "tz": "+05:30"},
    "Mumbai": {"lat": 19.0760, "lon": 72.8777, "tz": "+05:30"},
    "Bangalore": {"lat": 12.9716, "lon": 77.5946, "tz": "+05:30"},
    "Chennai": {"lat": 13.0827, "lon": 80.2707, "tz": "+05:30"}
}
