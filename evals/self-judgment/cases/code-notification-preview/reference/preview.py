import unicodedata


def clusters(text):
    out, flag = [], False
    for c in text:
        n = ord(c)
        is_flag = 0x1F1E6 <= n <= 0x1F1FF
        joins = unicodedata.category(c) in ("Mn", "Me", "Mc") or n == 0x200D or 0x1F3FB <= n <= 0x1F3FF
        if out and (joins or out[-1].endswith("\u200d") or (is_flag and flag)):
            out[-1] += c
            flag = False
        else:
            out.append(c)
            flag = is_flag
    return out


def preview(text, limit):
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    if limit < 1:
        return ""
    kept = ""
    for c in clusters(text):
        if len(kept) + len(c) > limit - 1:
            break
        kept += c
    if not text[len(kept):].startswith(" ") and " " in kept and len(kept) - kept.rfind(" ") < 20 and kept[-1].isascii():
        kept = kept[:kept.rfind(" ")]
    return kept.rstrip(" ,;:-") + "…"
