import re
from app.constants import STOP_WORDS


def clean_text(html: str) -> str:
    html = re.sub(r'\[\{.*?\}\]', '', html, flags=re.DOTALL)
    html = html.replace('\xa0', ' ').replace('\u200e', '').replace('\n', ' ').replace('\r', '')
    html = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b', '', html)
    html = re.sub(r'\+?\d[\d\s\-]{7,}\d', '', html)
    for word in STOP_WORDS:
        html = html.replace(word, '')
    lines = [line.strip() for line in html.split('.') if line.strip()]
    unique_lines = list(dict.fromkeys(lines))
    clean_text = '. '.join(unique_lines)
    return clean_text
