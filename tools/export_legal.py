"""
Export the legal documents shown inside GR-Number Finder to Markdown files in ../legal/.

© 2026 Asterisk Technologies. All rights reserved.

The wording lives in smc_legal.py (the app reads it from there). Run this script after changing
it, so the files in the repository always match what users see in the app:

    python3 tools/export_legal.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import smc_legal as L  # noqa: E402

OUT = os.path.join(ROOT, "legal")
FILES = {"eula": "EULA.md", "terms": "TERMS-OF-USE.md", "privacy": "PRIVACY-POLICY.md"}
V, P = L.VENDOR, L.PRODUCT


def contact(doc):
    s = f"Questions about this document can be sent to **{V['name']}**"
    if V.get("email"):
        s += f" at {V['email']}"
    if V.get("address"):
        s += f", {V['address']}"
    if V.get("phone"):
        s += f", phone {V['phone']}"
    if V.get("website"):
        s += f" · {V['website']}"
    s += "."
    if doc != "eula":
        s += " For questions about your own records, please contact your school."
    return s


def render(doc):
    title, version, effective = L.DOC_META[doc]
    text = L.DOCS[doc]
    out = [f"# {title}", "",
           f"**{P['name']}** · {P['edition']} · Version {version} · Effective {effective}", "",
           f"> **Summary:** {text['summary']}", "",
           "## Contents", ""]
    for i, (h, _) in enumerate(text["sections"], 1):
        out.append(f"{i}. [{h}](#{i}-{slug(h)})")
    n = len(text["sections"]) + 1
    out += [f"{n}. [Contact](#{n}-contact)", ""]
    for i, (h, blocks) in enumerate(text["sections"], 1):
        out += [f"## {i}. {h}", ""]
        for b in blocks:
            if isinstance(b, (list, tuple)):
                out += [f"- {x}" for x in b] + [""]
            else:
                out += [b, ""]
    out += [f"## {n}. Contact", "", contact(doc), "", "---", "", L.COPYRIGHT, ""]
    return "\n".join(out)


def slug(h):
    keep = "".join(c.lower() if c.isalnum() else ("-" if c in " -" else "") for c in h)
    while "--" in keep:
        keep = keep.replace("--", "-")
    return keep.strip("-")


def third_party():
    out = ["# Third-party notices", "",
           f"{P['name']} uses the open-source components below. Each is licensed under its own licence; "
           "nothing in the GR-Number Finder End-User License Agreement limits your rights under those licences.", "",
           "| Component | Licence | Website |", "|---|---|---|"]
    for name, _ver, lic, url in L.components():
        out.append(f"| {name} | {lic} | {url} |")
    out += ["", "Versions installed on a computer are shown in the app under **About → Open-source components**.", "",
            "---", "", L.COPYRIGHT, ""]
    return "\n".join(out)


def index():
    out = ["# Legal documents", "",
           f"**{P['name']}** · {P['edition']} · Version {P['version']}", "",
           L.COPYRIGHT, "",
           "| Document | Version | Effective | Applies to |", "|---|---|---|---|"]
    use = {"eula": "Installing and using the software", "terms": "Accounts and use of the app and its connected features",
           "privacy": "What data the software collects, uses and shares"}
    for k, f in FILES.items():
        t, v, e = L.DOC_META[k]
        out.append(f"| [{t}]({f}) | {v} | {e} | {use[k]} |")
    out.append("| [Third-party notices](THIRD-PARTY-NOTICES.md) | — | — | Open-source components and their licences |")
    out += ["", "The same documents are shown inside the app under **About** and at `/legal/eula`, `/legal/terms` "
            "and `/legal/privacy`. The Master user must accept the current EULA version before using the app.", "",
            "These files are generated from `smc_legal.py` by `tools/export_legal.py` — edit the wording there, then run the script.", ""]
    return "\n".join(out)


def main():
    os.makedirs(OUT, exist_ok=True)
    written = {}
    for k, f in FILES.items():
        written[f] = render(k)
    written["THIRD-PARTY-NOTICES.md"] = third_party()
    written["README.md"] = index()
    for f, body in written.items():
        with open(os.path.join(OUT, f), "w", encoding="utf-8") as fh:
            fh.write(body)
        print("wrote legal/" + f)


if __name__ == "__main__":
    main()
