"""Constants for Philips Hue (Cloud)."""

DOMAIN = "hue_cloud"

API_BASE = "https://api.meethue.com"
OAUTH2_AUTHORIZE = f"{API_BASE}/v2/oauth2/authorize"
OAUTH2_TOKEN = f"{API_BASE}/v2/oauth2/token"

CONF_USERNAME = "username"
DEVICE_TYPE = "home_assistant#hue_cloud"
SCAN_INTERVAL_SECONDS = 30
