"""Deterministic news classification and publication-age rules. No network access."""
from datetime import datetime, timedelta, timezone
import re
import unicodedata

IST = timezone(timedelta(hours=5, minutes=30))
SECTORS = {
    "budgets": ("union budget", "state budget", "budget allocation", "budget 20", "केंद्रीय बजट", "राज्य बजट", "बजट आवंटन"),
    "fisheries": ("fisheries", "aquaculture", "fish farming", "मत्स्य", "मछली पालन"),
    "poultry": ("poultry", "कुक्कुट", "मुर्गीपालन"),
    "dairy": ("dairy", "livestock", "animal husbandry", "milk producer", "cattle", "डेयरी", "पशुधन", "पशुपालन", "दुग्ध"),
    "mandi": ("minimum support price", "msp", "mandi", "commodity prices", "procurement price", "न्यूनतम समर्थन मूल्य", "एमएसपी", "मंडी"),
    "weather": ("weather advisory", "agromet", "meteorological", "मौसम सलाह", "कृषि मौसम"),
    "food": ("food processing", "food products", "खाद्य प्रसंस्करण"),
    "tax": ("gst", "taxation", "income tax", "tax relief", "जीएसटी", "आयकर"),
    "schemes": ("subsidy", "government scheme", "subsidies", "सब्सिडी", "सरकारी योजना"),
    "trade": ("exports", "imports", "export", "import", "dgft", "निर्यात", "आयात"),
    "energy": ("renewable energy", "solar power", "biogas", "नवीकरणीय ऊर्जा", "सौर ऊर्जा"),
    "logistics": ("logistics", "transport", "railway", "freight", "परिवहन", "रेलवे"),
    "skills": ("employment", "skill development", "jobs", "रोजगार", "कौशल विकास"),
    "startups": ("startup", "start-up", "स्टार्टअप"),
    "commerce": ("e-commerce", "ecommerce", "retail", "ई-कॉमर्स", "खुदरा"),
    "msme": ("msme", "manufacturing", "industrial cluster", "khadi", "एमएसएमई", "विनिर्माण"),
    "banking": ("rbi", "reserve bank", "banking", "bank", "loan", "credit", "government securities", "repo", "बैंक", "ऋण", "कर्ज"),
    "retail": ("rural entrepreneurship", "self help group", "village enterprise", "ग्रामीण उद्यम", "स्वयं सहायता समूह"),
    "agriculture": ("farmer", "agriculture", "agricultural", "crop", "irrigation", "किसान", "कृषि", "खेती", "फसल"),
    "technology": ("technology", "machinery", "farm mechanization", "प्रौद्योगिकी", "मशीनरी"),
    "mp": ("madhya pradesh business", "madhya pradesh economy", "मध्य प्रदेश अर्थव्यवस्था", "मध्य प्रदेश व्यवसाय"),
    "regional": ("district", "state government", "जिला", "राज्य सरकार"),
}

def category_for(title, summary=""):
    for text in (title.casefold(), summary.casefold()):
        for category, words in SECTORS.items():
            if any(word in text for word in words):
                return category
    return None

def geography(title, source_id):
    text = title.casefold()
    if source_id == "pib-bhopal" or any(x in text for x in ("madhya pradesh", "मध्य प्रदेश", "मध्यप्रदेश")):
        return "madhya_pradesh"
    if any(x in text for x in ("national", "india", "भारत", "राष्ट्रीय", "union government")):
        return "national"
    return "unspecified"

def headline_key(title):
    return " ".join(re.findall(r"[\w\u0900-\u097f]+", unicodedata.normalize("NFKC", title).casefold()))

def similar_title(a, b):
    x, y = headline_key(a), headline_key(b)
    if x == y:
        return bool(x)
    # Preserve distinct announcements when figures or dates differ.
    if set(re.findall(r"\d+", x)) != set(re.findall(r"\d+", y)):
        return False
    s, t = set(x.split()), set(y.split())
    return min(len(s), len(t)) >= 9 and len(s & t) / max(len(s | t), 1) >= 0.94
