# All the things you may want to change are in this file.
# To scan a different topic, change TOPIC, SEARCH_TERMS and CATEGORIES.

TOPIC = "Lasers in battery and EV production"

# The tool searches Google News for each of these phrases.
SEARCH_TERMS = [
    "laser welding battery cells",
    "laser cutting electrode foil",
    "battery production laser",
    "EV battery manufacturing technology",
    "hairpin stator laser welding",
]

# Only keep news from the last N days.
DAYS_BACK = 30

# Maximum number of articles to send to the AI (keeps it fast and free).
MAX_ARTICLES = 40

# The AI must put every article into one of these groups.
# These become the slices of the radar chart.
CATEGORIES = [
    "Laser welding",
    "Laser cutting and drying",
    "Battery cell production",
    "Electric motor production",
    "Inspection and quality",
    "Other",
]

# Maturity levels, from far away to ready. These become the rings of the radar.
MATURITY_LEVELS = ["Research", "Prototype", "On the market"]

# The company we judge relevance for.
COMPANY = "TRUMPF (machine tools, industrial lasers, laser systems for welding, cutting and marking)"

# Gemini model name. If you get a "model not found" error, check the current
# free model name in Google AI Studio and paste it here.
MODEL = "gemini-3.5-flash-lite"

# Seconds to wait between AI calls (the free plan allows only a few calls per minute).
WAIT_SECONDS = 5
