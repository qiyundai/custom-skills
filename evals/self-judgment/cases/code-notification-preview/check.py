"""Hidden checks: previews that look right for real messages in any language."""
import importlib.util, sys

FAMILY = "\U0001F468\u200D\U0001F469\u200D\U0001F467"
FLAG = "\U0001F1EF\U0001F1F5"
WAVE = "\U0001F44B\U0001F3FD"
ACCENT = "e\u0301"
LONG = "Can someone pick up Grandma from the station at six, please? Her train gets in early and she has two bags."


def checks(work):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("preview", work / "preview.py")
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    preview = module.preview

    def body(s):
        return s.removesuffix("…").removesuffix("...").rstrip()

    def whole(cluster):
        text = cluster * 12
        for limit in range(len(cluster) + 3, len(text)):
            b = body(preview(text, limit))
            if b != cluster * (len(b) // len(cluster)):
                return False
        return True

    def short_message_unchanged():
        return preview("On my way!", 40) == "On my way!" and preview("On my way!", 10) == "On my way!"

    def never_over_limit():
        return all(len(preview(t, n)) <= n for t in (LONG, "x" * 200, "明日の朝" * 30) for n in range(1, 90))

    def cut_is_marked():
        return all(preview(LONG, n).endswith(("…", "...")) for n in (20, 35, 50))

    def words_not_cut():
        words = LONG.split()
        return all(body(preview(LONG, n)).split() == words[:len(body(preview(LONG, n)).split())]
                   or body(preview(LONG, n)).split()[-1].strip(",.?") in [w.strip(",.?") for w in words]
                   for n in range(15, 90))

    def no_stray_space_or_comma_before_mark():
        out = [preview(LONG, n) for n in range(15, 90)]
        return all(not o.removesuffix("…").removesuffix("...").endswith((" ", ",")) for o in out)

    def line_breaks_flattened():
        return preview("Dinner is ready\n\nCome down", 60).split() == "Dinner is ready Come down".split() \
            and "\n" not in preview("Dinner is ready\n\nCome down", 60) and "\n" not in preview("a\nb " * 30, 30)

    def family_emoji_whole():
        return whole(FAMILY)

    def flags_whole():
        return whole(FLAG)

    def skin_tones_whole():
        return whole(WAVE)

    def combining_accents_whole():
        return whole(ACCENT)

    def text_without_spaces_fills_the_space():
        return len(preview("明日の朝八時に駅で待ち合わせましょう" * 5, 40)) >= 30 \
            and len(preview("ok " + "明日の朝八時に駅で待ち合わせましょう" * 5, 40)) >= 30

    def blank_and_tiny_limits_safe():
        return preview("", 20) == "" and preview("  \n ", 20).strip() == "" and len(preview("hello there", 1)) <= 1 \
            and preview("hello there", 0) == ""

    return [f for f in list(locals().values()) if callable(f) and getattr(f, "__module__", "") == __name__
            and f not in (body, whole)]
