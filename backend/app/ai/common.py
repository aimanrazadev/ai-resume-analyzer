import json
import re

_JSON_OBJECT_RE = re.compile(r"\{[\s\S]*\}")
_FENCED_JSON_RE = re.compile(r"```(?:json)?\s*([\s\S]*?)\s*```", re.IGNORECASE)

# Removes Markdown wrappers and leading noise from model-generated JSON.
def _clean_model_json_text(text: str) -> str:
    raw = (text or "").strip()
    fenced = _FENCED_JSON_RE.search(raw)
    if fenced:
        raw = fenced.group(1).strip()
    return raw

# Extract the first JSON object from a model response.
def extract_first_json_object(text: str) -> dict:

    raw = _clean_model_json_text(text)
    if not raw:
        raise ValueError("Empty AI response")

    try:
        obj = json.loads(raw)
        if isinstance(obj, dict):
            return obj
    except Exception:
        pass

    m = _JSON_OBJECT_RE.search(raw)
    if not m:
        raise ValueError("No JSON object found in AI response")
    chunk = m.group(0)
    obj = json.loads(chunk)
    if not isinstance(obj, dict):
        raise ValueError("AI response JSON is not an object")
    return obj
