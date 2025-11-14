# utils/clean.py
import re
from datetime import datetime

def norm_text(s):
    if not s: return ""
    return re.sub(r'\s+', ' ', s.strip())

def parse_price(price_text):
    if not price_text: return {"price_text": None, "is_free": False}
    t = price_text.strip().lower()
    if "free" in t:
        return {"price_text": "Free", "is_free": True}
    # keep raw value; you can add parsing to numeric if needed
    return {"price_text": price_text.strip(), "is_free": False}

def simple_skills_from_text(text, known=None):
    if not text: return []
    txt = text.lower()
    known = known or ["python","machine learning","data","sql","excel","javascript","react","django","flask","nlp","deep learning"]
    found = [k for k in known if k in txt]
    return list(sorted(set(found)))

def now_iso():
    return datetime.utcnow().isoformat()
