from collections import defaultdict
from models import CheckResult

CHECK_ID = "fonts"
CHECK_NAME = "Font Consistency Analysis"

SYSTEM_FONTS = {"arial", "calibri", "times new roman", "comic sans", "segoe ui", "verdana"}


async def run(ctx) -> CheckResult:
    try:
        inventory = defaultdict(lambda: {"pages": set(), "embedded": True, "type": "", "encoding": ""})
        for i, page in enumerate(ctx.doc):
            for f in page.get_fonts(full=True):
                # (xref, ext, type, basefont, name, encoding, ...)
                ext, ftype, basefont, name, encoding = f[1], f[2], f[3], f[4], (f[5] if len(f) > 5 else "")
                key = basefont or name
                # subset prefix like "ABCDEF+Helvetica" — strip
                if "+" in key and len(key.split("+")[0]) == 6:
                    key = key.split("+", 1)[1]
                inventory[key]["pages"].add(i + 1)
                inventory[key]["type"] = ftype
                inventory[key]["encoding"] = encoding
                if ext == "" or ftype in ("Type3",):
                    inventory[key]["embedded"] = False

        families = list(inventory.keys())
        flags = []
        details = [f"{len(families)} unique font(s): {', '.join(families) or '∅'}"]

        if len(families) >= 4:
            flags.append("fail")
            details.append("4+ font families — bank statements typically use 1-2")
        elif len(families) == 3:
            flags.append("warning")
            details.append("3 font families — borderline")

        sys_hits = [f for f in families if any(s in f.lower() for s in SYSTEM_FONTS)]
        if sys_hits:
            flags.append("warning")
            details.append(f"System fonts present (banks rarely use these): {sys_hits}")

        non_embedded = [f for f, info in inventory.items() if not info["embedded"]]
        if non_embedded:
            flags.append("warning")
            details.append(f"Non-embedded fonts: {non_embedded}")

        # Font appears on only one page in a multi-page doc → suspicious
        if ctx.doc.page_count > 1:
            isolated = [f for f, info in inventory.items() if len(info["pages"]) == 1]
            if len(isolated) >= 2:
                flags.append("warning")
                details.append(f"Fonts appearing on only one page: {isolated}")

        if "fail" in flags:
            status = "fail"
        elif "warning" in flags:
            status = "warning"
        else:
            status = "pass"

        summary = {
            "pass": "Font usage is consistent and embedded",
            "warning": "Font usage has some irregularities",
            "fail": "Font usage strongly suggests editing",
        }[status]

        evidence = {k: {"pages": sorted(v["pages"]), "embedded": v["embedded"],
                       "type": v["type"], "encoding": v["encoding"]}
                    for k, v in inventory.items()}
        return CheckResult(check_id=CHECK_ID, check_name=CHECK_NAME, status=status,
                           summary=summary, details=details, evidence={"fonts": evidence})
    except Exception as e:
        return CheckResult(check_id=CHECK_ID, check_name=CHECK_NAME, status="error",
                           summary=f"Error: {e}", details=[str(e)])
