# Cache TTL (seconds)
CACHE_TTL_SEARCH = 300  # 5 minutes
CACHE_TTL_LISTING = 600  # 10 minutes
# Pagination
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100
# API
API_V1_STR = "/api/v1"
PROJECT_NAME = "Ads Catalog API"
# Security (should be overridden in .env)
SECRET_KEY = "change-me-in-production"
ALGORITHM = "HS256"
KM_TO_METERS = 1000
MIN_YEAR = 1900
MAX_YEAR = 2026
MIN_LAT = -90
MAX_LAT = 90
MIN_LON = -180
MAX_LON = 180
MAX_RADIUS = 500
