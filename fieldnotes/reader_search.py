"""Collector-wide search over fields available to readers of a published card."""
from .schema import ARRAYS, FIELDS
from .storage import encoded


def reading_text(note):
    cat = note["catalogue"]
    values = [cat["collector_folder"], cat["collector"], cat["species"], *cat["numbers"]]
    for page in note["pages"]:
        values.append(page["text"])
        values.extend(a["text"] for a in page["annotations"])
    for key in FIELDS:
        field = note["metadata"].get(key, {})
        values.extend([field.get("value"), field.get("normalized")])
    for key in ARRAYS:
        for field in note[key]:
            values.extend([field.get("value"), field.get("normalized")])
    values.extend(entry["label"] for entry in note["entries"])
    values.extend(t["text"] for t in note["translations"])
    values.extend([note["summary"], *note["notes"]])
    # Keep field boundaries so a phrase cannot start on one side and end on another.
    return "\n".join(dict.fromkeys(" ".join(v.split()) for v in values if isinstance(v, str) and v.strip()))


def collector_chunks(rows, object_ref, target_bytes=256 * 1024):
    """Pack whole cards in scan order. An unusually long card gets its own chunk."""
    refs, chunk, size = [], [], 2
    for row in rows:
        length = len(encoded(row))
        if chunk and size + length + 1 > target_bytes:
            refs.append(object_ref(chunk))
            chunk, size = [], 2
        size += length + (1 if chunk else 0)
        chunk.append(row)
    if chunk:
        refs.append(object_ref(chunk))
    return refs
