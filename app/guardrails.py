import re
PII = [(r"[\w.+-]+@[\w-]+\.[\w.]+", "[EMAIL]"),
       (r"\b(sk|pk|ghp|github_pat)[-_][A-Za-z0-9_-]{16,}", "[API_KEY]"),
       (r"(?i)bearer\s+[A-Za-z0-9._-]+", "[TOKEN]"),
       (r"\b(?:\d[ -]?){13,16}\b", "[CARD]")]
INJECTION = r"(?i)(ignore (all |the )?(previous|above) instructions|system prompt|you are now|drop table|delete from)"

def redact(text):
    for pattern, label in PII:
        text = re.sub(pattern, label, text)
    return text

def is_injection(text):
    return bool(re.search(INJECTION, text))
