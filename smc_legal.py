"""
SMC School GR-Number Finder — product information and legal texts.

© 2026 Asterisk Technologies. All rights reserved.

Edit VENDOR below to add the company's contact details; they appear on the About page and in every
legal document. Raise a document's version (and effective date) whenever its wording changes —
a new EULA version asks the Master user to accept it again.
"""
import datetime as _dt
import hashlib
import os
import platform
import sqlite3
import sys

# ---------------------------------------------------------------- product & company
VENDOR = {
    "name": "Asterisk Technologies",
    "email": "",          # e.g. "support@example.com"  — shown only when filled in
    "website": "",        # e.g. "https://www.example.com"
    "phone": "",
    "address": "",        # registered office, one line
    "country": "India",
}
PRODUCT = {
    "name": "SMC School GR-Number Finder",
    "short": "GR-Number Finder",
    "edition": "School Edition",
    "version": "2026.12",
    "channel": "Stable",
    "released": "7 December 2026",
}
COPYRIGHT = f"© 2026 {VENDOR['name']}. All rights reserved."
DOC_META = {   # document key -> (title, version, effective date)
    "eula": ("End-User License Agreement", "1.0", "7 December 2026"),
    "terms": ("Terms of Use", "1.0", "7 December 2026"),
    "privacy": ("Privacy Policy", "1.0", "7 December 2026"),
}
EULA_VERSION = DOC_META["eula"][1]

_BASE = os.path.dirname(os.path.abspath(__file__))
_FILES = ["smc_gr_finder.py", "smc_ui.py", "smc_ai.py", "smc_legal.py"]


def build_info():
    """Build ID = fingerprint of the program files, so every change of the code gets its own ID."""
    h, newest = hashlib.sha256(), 0.0
    for f in _FILES:
        p = os.path.join(_BASE, f)
        if os.path.exists(p):
            with open(p, "rb") as fh:
                h.update(fh.read())
            newest = max(newest, os.path.getmtime(p))
    built = _dt.datetime.fromtimestamp(newest) if newest else _dt.datetime.now()
    return {"build": f"{built:%Y%m%d}.{h.hexdigest()[:8]}", "built": f"{built.day} {built:%B %Y}, {built:%H:%M}"}


BUILD = build_info()


def components():
    """Open-source components the software uses, with the version installed on this computer."""
    try:
        import importlib.metadata as md
        ver = lambda p: md.version(p)
    except Exception:          # pragma: no cover
        ver = lambda p: ""
    rows = [("Python", platform.python_version(), "Python Software Foundation License", "https://www.python.org/psf/license/"),
            ("SQLite", sqlite3.sqlite_version, "Public domain", "https://www.sqlite.org/copyright.html")]
    for pkg, name, lic, url in [("flask", "Flask", "BSD-3-Clause", "https://flask.palletsprojects.com/"),
                                ("werkzeug", "Werkzeug", "BSD-3-Clause", "https://werkzeug.palletsprojects.com/"),
                                ("jinja2", "Jinja", "BSD-3-Clause", "https://jinja.palletsprojects.com/"),
                                ("markupsafe", "MarkupSafe", "BSD-3-Clause", "https://markupsafe.palletsprojects.com/"),
                                ("itsdangerous", "ItsDangerous", "BSD-3-Clause", "https://itsdangerous.palletsprojects.com/"),
                                ("click", "Click", "BSD-3-Clause", "https://click.palletsprojects.com/"),
                                ("blinker", "Blinker", "MIT", "https://blinker.readthedocs.io/"),
                                ("xlrd", "xlrd", "BSD-3-Clause", "https://github.com/python-excel/xlrd"),
                                ("openpyxl", "openpyxl", "MIT", "https://openpyxl.readthedocs.io/"),
                                ("et-xmlfile", "et_xmlfile", "MIT", "https://foss.heptapod.net/openpyxl/et_xmlfile")]:
        try:
            rows.append((name, ver(pkg), lic, url))
        except Exception:
            pass
    rows.append(("Roboto Flex font", "Google Fonts", "SIL Open Font License 1.1", "https://fonts.google.com/specimen/Roboto+Flex"))
    return rows


def system_info():
    return {"python": platform.python_version(), "os": f"{platform.system()} {platform.release()}",
            "machine": platform.machine(), "sqlite": sqlite3.sqlite_version, "exe": sys.executable}


# ---------------------------------------------------------------- legal texts
# Each document: summary + sections (heading, [paragraph strings or lists of bullet strings]).
V = VENDOR["name"]
P = PRODUCT["name"]

EULA = {
    "summary": f"This agreement lets your school install and use {P} for its own administration. The software stays the property of {V}; your school's data stays yours. Please read it carefully — installing or using the software means you accept it.",
    "sections": [
        ("About this agreement", [
            f"This End-User License Agreement (“Agreement”) is a legal agreement between {V} (“{V.split()[0]}”, “we”, “us”) and the school, institution or organisation that installs or uses {P} (“Licensee”, “you”).",
            "By installing, copying, opening or using the Software, or by selecting “I agree”, you accept this Agreement on behalf of the Licensee and confirm that you are authorised to do so. If you do not agree, do not install or use the Software.",
        ]),
        ("Definitions", [[
            "“Software” means the GR-Number Finder program files, the database structure, updates we supply, and their documentation.",
            "“Documentation” means the setup guides, product manual, specification and in-app help supplied with the Software.",
            "“Licensee Data” means all information you enter into or import into the Software, including student records, user accounts, photos and logs.",
            "“Authorised Users” means your employees and staff to whom you issue an account.",
        ]]),
        ("License grant", [
            "Subject to this Agreement, we grant you a non-exclusive, non-transferable, non-sublicensable licence to:",
            ["install the Software on one production computer controlled by you, plus reasonable backup and test copies;",
             "allow any number of Authorised Users to access it over your own network; and",
             "use it only for your internal school administration and record-keeping."],
        ]),
        ("Restrictions", [
            "Except where the law expressly allows it, you must not:",
            ["sell, rent, lease, lend, sublicense, distribute or publish the Software, or provide it as a hosted service to third parties;",
             "reverse engineer, decompile or disassemble the Software, or remove licence checks or technical protections;",
             "remove, hide or change any copyright, trademark or other notice;",
             "use the Software to build a competing product, or copy its design or content for that purpose;",
             "use the Software for any unlawful purpose, or to process personal data without a lawful basis; or",
             "publish the Software on the public internet without appropriate security (it is designed for a private school network)."],
        ]),
        ("Ownership and intellectual property", [
            f"The Software is licensed, not sold. {V} and its licensors own all rights, title and interest in the Software, including copyright, designs, trademarks and know-how. {COPYRIGHT}",
            "If you send us suggestions or feedback, we may use them without obligation to you.",
        ]),
        ("Your data and your responsibilities", [
            "You own the Licensee Data. The Software stores it on your computer; we do not receive or access it unless you choose to share it with us (for example for support).",
            ["You are responsible for collecting and using personal data (including data about children) lawfully, and for obtaining any consent or giving any notice the law requires;",
             "you are responsible for the security of the computer, network and accounts used to run the Software, and for keeping passwords confidential; and",
             "you are responsible for keeping backups. The Software includes backup tools, but you must check that they work for you."],
        ]),
        ("Third-party components", [
            "The Software includes open-source components that are licensed to you under their own licences (listed under About → Open-source components). Nothing in this Agreement limits your rights under those licences.",
        ]),
        ("Updates and support", [
            "We may provide updates, fixes or new versions. Updates are covered by this Agreement unless they come with their own terms. We are not obliged to provide updates or support unless we agree to do so separately in writing.",
        ]),
        ("No warranty", [
            "The Software is provided “as is” and “as available”. To the fullest extent permitted by law, we disclaim all warranties, express or implied, including merchantability, fitness for a particular purpose, accuracy and non-infringement.",
            "Automated checks and AI suggestions are aids only — they can be wrong or incomplete. You must verify records before relying on them for certificates, admissions or official reports.",
        ]),
        ("Limitation of liability", [
            "To the fullest extent permitted by law, we are not liable for any indirect, incidental, special, consequential or punitive damages, or for loss of data, profits, revenue or goodwill, arising out of or related to the Software.",
            "Our total liability for all claims relating to the Software is limited to the amount you paid for the Software in the twelve (12) months before the claim or, if you paid nothing, one thousand Indian rupees (INR 1,000).",
            "Nothing in this Agreement limits liability that cannot be limited by law.",
        ]),
        ("Indemnity", [
            "You will defend and indemnify us against claims arising from your misuse of the Software, your breach of this Agreement, or the unlawful collection or use of Licensee Data.",
        ]),
        ("Term and termination", [
            "This Agreement starts when you first install or use the Software and continues until terminated. It ends automatically if you breach it and do not remedy the breach within fifteen (15) days of notice. You may end it at any time by uninstalling the Software.",
            "On termination you must stop using the Software and delete all copies, except that you may keep and export your Licensee Data. Sections on ownership, warranty, liability, indemnity and governing law survive termination.",
        ]),
        ("Governing law", [
            f"This Agreement is governed by the laws of India. The courts having jurisdiction over the registered office of {V} have exclusive jurisdiction, unless the law requires otherwise.",
        ]),
        ("General", [[
            "This Agreement, together with the Terms of Use and Privacy Policy, is the entire agreement about the Software and replaces earlier understandings.",
            "If any part is found unenforceable, the rest remains in effect.",
            "Not enforcing a right is not a waiver of it.",
            "You may not assign this Agreement without our written consent; we may assign it to a successor of our business.",
            "We may update this Agreement for new versions of the Software. The Master user is asked to accept a new version before continuing to use the Software.",
        ]]),
    ],
}

TERMS = {
    "summary": f"These terms apply to everyone who signs in to {P} and to its connected features. In short: use your own account, use it only for school work, and remember that actions are logged to keep student records safe.",
    "sections": [
        ("Who these terms apply to", [
            f"These Terms of Use (“Terms”) apply to every person who has an account in {P} — Master, Administrative and Local users — and to the use of its online and connected features. They work together with the End-User License Agreement accepted by your school and with the Privacy Policy.",
            "By signing in you agree to these Terms. If you do not agree, do not sign in, and speak to your school's Master user.",
        ]),
        ("Your account", [[
            "Accounts are created by your school's Master user. Your access level decides what you can see and do.",
            "Keep your password secret, do not share your account, and choose a password you do not use elsewhere.",
            "Use “Keep me signed in” only on your own device, and sign out on shared computers.",
            "You are responsible for actions taken with your account. Tell the Master user straight away if you think someone else has used it.",
        ]]),
        ("Acceptable use", [
            "Use the software only for authorised school work. In particular, you must not:",
            ["look up, copy, export, print, photograph or share student information for any personal or unauthorised purpose;",
             "enter information you know to be false, or change records without authority;",
             "try to get around access levels, guess other people's passwords, or open pages you are not allowed to use;",
             "probe, scan, overload or interfere with the software, the computer running it or the school network; or",
             "use the software in a way that breaks the law or your school's policies."],
        ]),
        ("Monitoring and activity logs", [
            "To protect student records, the software records every sign-in and every change in an activity log, including the time, the user, the network address and the type of device. An automated watchdog raises alerts about unusual activity — for example many deletions, wrong passwords, new devices or work at unusual hours.",
            "Master users (and, if the school allows it, Administrative users) can see these logs, see who is online and sign a user out. By using the software you acknowledge this monitoring.",
        ]),
        ("Online and connected features", [
            f"The software runs on your school's own computer and network — {V} does not operate a cloud service for it. Some optional features connect to other services:",
            ["Email alerts are sent through the email provider your school chooses; that provider's terms and privacy policy apply to those emails.",
             "The Roboto font may be downloaded from Google Fonts by your browser. A Master user can switch to “This device's own font” to avoid this.",
             "Access from phones and other computers works over the school's network. Access from outside school should only be set up through a secure private network (VPN) arranged by your school."],
            "Availability depends on the school computer being switched on and connected. We do not promise uninterrupted availability of connected features.",
        ]),
        ("Accuracy of records", [
            "Records are maintained by your school. Automated checks, spelling suggestions and alerts are aids and may be wrong — check important information against the original documents before issuing certificates or reports.",
        ]),
        ("Suspension", [
            "Your school can disable or delete your account at any time. Access may also end if your school's licence ends or if these Terms are broken.",
        ]),
        ("Changes to these Terms", [
            "We may update these Terms. The version and effective date are shown at the top of this page. Continuing to use the software after an update means you accept the updated Terms.",
        ]),
        ("Disclaimers and liability", [
            "The warranty disclaimer and limits of liability in the End-User License Agreement also apply to these Terms.",
        ]),
    ],
}

PRIVACY = {
    "summary": f"Your school's data stays on your school's computer. {V} does not collect, receive, sell or analyse it, and the software sends no usage data (“telemetry”) to us. This policy explains exactly what the software stores, why, and the few optional features that talk to other services.",
    "sections": [
        ("Who is responsible", [
            "The school or institution that runs the software decides why and how personal data is processed. It is the data controller (the “data fiduciary” under India's Digital Personal Data Protection Act, 2023) and is responsible for meeting the law.",
            f"{V} provides the software only. We do not host it and have no access to the data stored in it, unless the school chooses to share data with us — for example to get support. Any such sharing is handled confidentially and only for that purpose.",
        ]),
        ("Information the software stores", [
            ["**Student records** — GR number, surname, first name, father's name, religion, sub-caste, birth place, date of birth, date and standard of admission, date and standard of leaving.",
             "**User accounts** — username, a protected (hashed) password, access level, active status, last sign-in time, optional email address and alert preference, optional profile photo.",
             "**Activity log** — time, user, action, details of the change, network (IP) address and type of device and browser.",
             "**Alerts** — what was noticed, when, and who has read it.",
             "**Settings** — school name, logo, colours, login page picture, network and backup choices, and the school's email account details (including its password) if email alerts are set up.",
             "**Backups** — complete copies of all of the above, on the school computer and on any USB drive the school approves."],
        ]),
        ("Information stored in your browser", [
            ["One **session cookie** keeps you signed in. It is strictly necessary and contains no student data.",
             "**Preferences** such as theme, text size, menu style and dashboard layout are kept in the browser's local storage on that device only.",
             "A short list of **recently opened students** (GR number and name) is kept on that device so you can reopen them quickly. Clear it with “Clear” on the dashboard, or by clearing the browser's site data."],
            "The software does not use advertising, tracking or analytics cookies.",
        ]),
        ("Why the information is used", [[
            "to keep the school's General Register and find, check, print and export records;",
            "to control who can see and change what (accounts and access levels);",
            "to keep records safe: activity logs, alerts about unusual activity, backups and restore; and",
            "to send alerts by email when the school has switched this on.",
        ]]),
        ("Automated checks and AI", [
            "The built-in AI runs entirely on the school's computer. It learns from the school's own records to suggest spellings, flag unusual dates or possible duplicate students, and spot unusual activity. No data is sent to any external AI service. The AI does not make decisions about anyone — it only shows hints and alerts that a person reviews.",
        ]),
        ("Sharing and third-party services", [
            f"{V} does not sell or share personal data. Information leaves the school computer only in these situations, all controlled by the school:",
            ["**Email alerts** — alert messages (which can include student names and GR numbers) are sent through the school's chosen email provider to the addresses the school sets.",
             "**Fonts** — when the Roboto font is selected, browsers download it from Google Fonts. Google receives the browser's IP address and type, but no records. Choose “This device's own font” in Settings to avoid this.",
             "**Exports, prints and backups** — files the school exports, prints, downloads or copies to a USB drive are outside the software and must be protected by the school."],
        ]),
        ("How long information is kept", [
            ["Student records and user accounts — until the school deletes them.",
             "Activity log — the newest 50,000 entries; older entries are removed automatically.",
             "Alerts — the newest 5,000.",
             "Settings history — the last 60 changes.",
             "Backups on the computer — the newest 40; USB backups follow the history rule the school chooses.",
             "Deleted records disappear from the live register immediately but remain inside earlier backups until those backups are replaced."],
        ]),
        ("How information is protected", [[
            "passwords stored only as salted PBKDF2-SHA256 hashes;",
            "three access levels, automatic lock-out after repeated wrong passwords and protection against forged requests;",
            "an activity log of every action and alerts about unusual activity;",
            "optional restriction to listed devices, and the option to switch off access from other devices; and",
            "automatic backups, with optional AES-256 password-protected USB backups.",
        ]]),
        ("Rights of students, parents and staff", [
            "People whose data is in the register can ask the school to see, correct, update or delete their information, or raise a concern, as allowed by applicable law. Please contact the school — it controls the data and the software lets it view, correct, export and delete records.",
        ]),
        ("Children's data", [
            "The register contains information about children. The school is responsible for having a lawful basis for processing it and for obtaining verifiable parental consent where the law requires it.",
        ]),
        ("Where information is stored", [
            "On the computer that runs the software, at the school, and on drives the school approves. The software itself does not transfer data to other countries; an email provider or Google Fonts may process the limited data described above in other countries under their own policies.",
        ]),
        ("Changes to this policy", [
            "We may update this policy when the software changes. The version and effective date are shown at the top of this page.",
        ]),
    ],
}

DOCS = {"eula": EULA, "terms": TERMS, "privacy": PRIVACY}


# ---------------------------------------------------------------- page template
LEGAL_TEMPLATE = r"""{% extends "base.html" %}{% block title %}{{ page_title }} · {{ product.short }}{% endblock %}{% block body %}
<div class="lc">
 <header class="lc-top">
  <a class="brand" href="{{ url_for('dashboard') if viewer else url_for('login') }}">{% with cls='' %}{% include 'logo.html' %}{% endwith %}<div><b>{{ S.school_name }}</b><span>{{ product.short }} · Legal & About</span></div></a>
  <div class="row" style="gap:8px">
   <button type="button" class="ibtn" onclick="smcTheme()" aria-label="Light or dark">{{ ic('moon', 18, 'th-moon') }}{{ ic('sun', 18, 'th-sun') }}</button>
   <button type="button" class="btn ghost sm" onclick="print()">{{ ic('printer', 15) }} Print</button>
   {% if viewer %}<a class="btn sm" href="{{ url_for('dashboard') }}">{{ ic('arrow', 15) }} Back to the app</a>{% else %}<a class="btn sm" href="{{ url_for('login') }}">{{ ic('user', 15) }} Sign in</a>{% endif %}
  </div>
 </header>
 <div class="lc-body">
  <nav class="lc-nav" aria-label="Legal documents">
   <p class="lc-nh">Product</p>
   <a class="{{ 'on' if doc == 'about' }}" href="{{ url_for('legal', doc='about') }}">{{ ic('info') }}<span>About & version</span></a>
   <a class="{{ 'on' if doc == 'licenses' }}" href="{{ url_for('legal', doc='licenses') }}">{{ ic('code') }}<span>Open-source components</span></a>
   <p class="lc-nh">Legal</p>
   {% for k, (t, ver, eff) in docs_meta.items() %}<a class="{{ 'on' if doc == k }}" href="{{ url_for('legal', doc=k) }}">{{ ic('scale' if k == 'eula' else ('file' if k == 'terms' else 'shield')) }}<span>{{ t }}</span></a>{% endfor %}
   <div class="lc-copy">{{ copyright }}</div>
  </nav>
  <main class="lc-main">

{% if doc == 'about' %}
  <section class="lc-hero">
   <div class="lc-mark">{% with cls='big' %}{% include 'logo.html' %}{% endwith %}</div>
   <div><p class="lc-kick">{{ product.edition }}</p><h1>{{ product.name }}</h1>
    <p class="muted" style="margin:0">Every student's record, one search away.</p>
    <div class="lc-chips"><span class="chip on">Version {{ product.version }}</span><span class="chip">Build {{ build.build }}</span><span class="chip">{{ product.channel }}</span></div></div>
  </section>
  <div class="grid g11" style="margin-top:18px">
   <div class="card"><div class="ht"><div class="ti">{{ ic('info') }}</div><div><h3>Version information</h3><p>Quote this when you contact support.</p></div>
     <button type="button" class="btn sm ghost end" id="copyinfo">{{ ic('save', 14) }} Copy</button></div>
    <div class="kv"><span class="muted">Product</span><b>{{ product.name }}</b></div>
    <div class="kv"><span class="muted">Edition</span><b>{{ product.edition }}</b></div>
    <div class="kv"><span class="muted">Version</span><b class="mono">{{ product.version }}</b></div>
    <div class="kv"><span class="muted">Build ID</span><b class="mono">{{ build.build }}</b></div>
    <div class="kv"><span class="muted">Built</span><b>{{ build.built }}</b></div>
    <div class="kv"><span class="muted">Release</span><b>{{ product.channel }} · {{ product.released }}</b></div>
    <div class="kv"><span class="muted">Licensed to</span><b>{{ S.school_name }}</b></div>
   </div>
   <div class="card"><div class="ht"><div class="ti">{{ ic('users') }}</div><div><h3>Company</h3><p>Developer and copyright holder.</p></div></div>
    <div class="kv"><span class="muted">Developed by</span><b>{{ vendor.name }}</b></div>
    {% if vendor.address %}<div class="kv"><span class="muted">Address</span><b style="text-align:right">{{ vendor.address }}</b></div>{% endif %}
    {% if vendor.email %}<div class="kv"><span class="muted">Email</span><b><a href="mailto:{{ vendor.email }}">{{ vendor.email }}</a></b></div>{% endif %}
    {% if vendor.phone %}<div class="kv"><span class="muted">Phone</span><b>{{ vendor.phone }}</b></div>{% endif %}
    {% if vendor.website %}<div class="kv"><span class="muted">Website</span><b><a href="{{ vendor.website }}" target="_blank" rel="noopener">{{ vendor.website }}</a></b></div>{% endif %}
    <div class="kv"><span class="muted">Country</span><b>{{ vendor.country }}</b></div>
    <div class="kv"><span class="muted">Copyright</span><b style="text-align:right">{{ copyright }}</b></div>
   </div>
  </div>
  <div class="card"><div class="ht"><div class="ti">{{ ic('scale') }}</div><div><h3>Legal documents</h3><p>The rules for installing, using and protecting data in {{ product.short }}.</p></div></div>
   <div class="lc-docs">{% for k, (t, ver, eff) in docs_meta.items() %}<a class="lc-doc" href="{{ url_for('legal', doc=k) }}"><span class="ti">{{ ic('scale' if k == 'eula' else ('file' if k == 'terms' else 'shield')) }}</span><span><b>{{ t }}</b><small>Version {{ ver }} · effective {{ eff }}</small></span>{{ ic('arrow', 16) }}</a>{% endfor %}
    <a class="lc-doc" href="{{ url_for('legal', doc='licenses') }}"><span class="ti">{{ ic('code') }}</span><span><b>Open-source components</b><small>{{ comps|length }} components and their licences</small></span>{{ ic('arrow', 16) }}</a></div>
  </div>
  {% if is_master %}<div class="grid g11">
   <div class="card"><div class="ht"><div class="ti">{{ ic('cpu') }}</div><div><h3>This installation</h3><p>Visible to Master users only.</p></div></div>
    <div class="kv"><span class="muted">Operating system</span><b>{{ sysinfo.os }} ({{ sysinfo.machine }})</b></div>
    <div class="kv"><span class="muted">Python</span><b class="mono">{{ sysinfo.python }}</b></div>
    <div class="kv"><span class="muted">SQLite</span><b class="mono">{{ sysinfo.sqlite }}</b></div>
    <div class="kv"><span class="muted">Database size</span><b>{{ db_size }}</b></div>
    <div class="kv"><span class="muted">Students · Users</span><b>{{ '{:,}'.format(n_students) }} · {{ n_users }}</b></div>
    <div class="kv"><span class="muted">Running for</span><b>{{ uptime }}</b></div>
   </div>
   <div class="card"><div class="ht"><div class="ti">{{ ic('check') }}</div><div><h3>License acceptance</h3><p>Who accepted the End-User License Agreement.</p></div></div>
    {% if S.eula_version %}<div class="kv"><span class="muted">EULA version accepted</span><b>{{ S.eula_version }}</b></div>
    <div class="kv"><span class="muted">Accepted by</span><b>{{ S.eula_by }}</b></div>
    <div class="kv"><span class="muted">Date</span><b>{{ S.eula_at }}</b></div>
    <div class="kv"><span class="muted">On behalf of</span><b>{{ S.school_name }}</b></div>
    {% else %}<p class="muted">Not accepted yet.</p>{% endif %}
   </div>
  </div>{% endif %}
  <p class="muted small" style="text-align:center;margin-top:8px">{{ product.name }} is protected by copyright law and international treaties. Unauthorised copying or distribution may result in civil and criminal penalties.</p>
  <script>
  document.getElementById("copyinfo").onclick = e => {
    const t = {{ ("%s %s (%s)\nVersion %s · Build %s · Built %s\nLicensed to %s\n%s" % (product.name, product.edition, product.channel, product.version, build.build, build.built, S.school_name, copyright))|tojson }};
    const b = e.target.closest("button"), done = () => { b.lastChild.textContent = " Copied ✓"; };
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(t).then(done);
    else { const a = document.createElement("textarea"); a.value = t; document.body.appendChild(a); a.select(); try { document.execCommand("copy"); done(); } catch (x) {} a.remove(); }
  };
  </script>

{% elif doc == 'licenses' %}
  <article class="lc-paper">
   <p class="lc-kick">Product</p><h1>Open-source components</h1>
   <p class="lc-lead">{{ product.short }} is built with the following open-source software. We are grateful to their authors. Each component is licensed under its own licence, which you can read at the link shown. Nothing in the End-User License Agreement limits your rights under these licences.</p>
   <div class="scroll" style="max-height:none"><table><thead><tr><th>Component</th><th>Version</th><th>Licence</th><th>Project</th></tr></thead><tbody>
   {% for n, v, l, u in comps %}<tr><td><b>{{ n }}</b></td><td class="mono">{{ v }}</td><td>{{ l }}</td><td><a href="{{ u }}" target="_blank" rel="noopener">{{ u.split('//')[1].rstrip('/') }}</a></td></tr>{% endfor %}
   </tbody></table></div>
   <p class="muted small">Interface icons and the built-in login artwork were drawn for {{ product.short }}. {{ copyright }}</p>
  </article>

{% else %}
  <article class="lc-paper">
   <p class="lc-kick">Legal</p>
   <h1>{{ meta[0] }}</h1>
   <div class="lc-chips"><span class="chip on">Version {{ meta[1] }}</span><span class="chip">Effective {{ meta[2] }}</span><span class="chip">{{ product.name }}</span></div>
   <div class="lc-sum">{{ ic('info', 20) }}<p>{{ text.summary }}</p></div>
   <nav class="lc-toc" aria-label="Contents"><b>Contents</b><ol>{% for h, blocks in text.sections %}<li><a href="#s{{ loop.index }}">{{ h }}</a></li>{% endfor %}<li><a href="#contact">Contact</a></li></ol></nav>
   {% for h, blocks in text.sections %}<section id="s{{ loop.index }}"><h2><span>{{ loop.index }}.</span> {{ h }}</h2>
    {% for b in blocks %}{% if b is string %}<p>{{ b|legalmd }}</p>{% else %}<ul>{% for li in b %}<li>{{ li|legalmd }}</li>{% endfor %}</ul>{% endif %}{% endfor %}</section>{% endfor %}
   <section id="contact"><h2><span>{{ text.sections|length + 1 }}.</span> Contact</h2>
    <p>Questions about this document can be sent to <b>{{ vendor.name }}</b>{% if vendor.email %} at <a href="mailto:{{ vendor.email }}">{{ vendor.email }}</a>{% endif %}{% if vendor.address %}, {{ vendor.address }}{% endif %}{% if vendor.phone %}, phone {{ vendor.phone }}{% endif %}{% if vendor.website %} · <a href="{{ vendor.website }}" target="_blank" rel="noopener">{{ vendor.website }}</a>{% endif %}.{% if doc != 'eula' %} For questions about your own records, please contact your school.{% endif %}</p></section>
   <p class="lc-end">{{ copyright }} · {{ meta[0] }} version {{ meta[1] }}, effective {{ meta[2] }}.</p>
  </article>
  {% if accept %}<form method="post" action="{{ url_for('eula_accept') }}" class="lc-accept"><input type="hidden" name="csrf" value="{{ csrf }}">
   <div class="lc-acc-in">
    <label class="check"><input type="checkbox" name="agree" required><span>I have read and agree to the End-User License Agreement (version {{ meta[1] }}) on behalf of <b>{{ S.school_name }}</b>.</span></label>
    <div class="row"><a class="btn ghost" href="{{ url_for('logout') }}">Decline and sign out</a><button class="btn">{{ ic('check', 16) }} Accept and continue</button></div>
   </div></form>{% endif %}
{% endif %}
  </main>
 </div>
 <footer class="lc-foot">{{ copyright }} · {{ product.name }} {{ product.version }} (build {{ build.build }})</footer>
</div>
{% endblock %}"""

LEGAL_CSS = r"""
/* ================= legal & about centre ================= */
.lc{min-height:100vh;display:flex;flex-direction:column}
.lc-top{position:sticky;top:0;z-index:10;display:flex;justify-content:space-between;align-items:center;gap:12px;padding:12px 28px;background:var(--topbg);backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);border-bottom:1px solid var(--line)}
.lc-body{flex:1;display:grid;grid-template-columns:270px minmax(0,1fr);gap:28px;max-width:1260px;width:100%;margin:0 auto;padding:28px}
.lc-nav{position:sticky;top:96px;align-self:start;display:flex;flex-direction:column;gap:2px}
.lc-nh{font-size:11.5px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--m);margin:14px 12px 6px}
.lc-nav a{display:flex;align-items:center;gap:12px;padding:10px 12px;border-radius:var(--rn);color:var(--m);text-decoration:none;font-weight:560}
.lc-nav a:hover{background:var(--hover);color:var(--t)}
.lc-nav a.on{background:var(--rail-on);color:var(--rail-on-t)}
.lc-copy{margin:22px 12px 0;font-size:12px;color:var(--m);line-height:1.5}
.lc-main{min-width:0}
.lc-hero{display:flex;gap:24px;align-items:center;padding:28px;border-radius:var(--r);background:linear-gradient(135deg,var(--af1),var(--af2));border:1px solid var(--glassb)}
.lc-hero h1{margin:2px 0 6px;font-size:34px}
.lc-mark .logo,.lc-mark .brandmark{width:88px;height:88px;border-radius:24px;font-size:26px}
.lc-kick{margin:0;font-size:12.5px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--acc)}
.lc-chips{display:flex;flex-wrap:wrap;gap:4px;margin-top:12px}.lc-chips .chip{margin:0;cursor:default}
.lc-docs{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px}
.lc-doc{display:flex;align-items:center;gap:14px;padding:14px;border-radius:16px;border:1px solid var(--line);text-decoration:none;color:var(--t);background:var(--inp);transition:background .15s,transform .15s}
.lc-doc:hover{background:var(--hover);transform:translateY(-1px)}.lc-doc>span:nth-child(2){flex:1;display:flex;flex-direction:column}.lc-doc small{color:var(--m);font-size:12.5px}
.lc-paper{background:var(--card);border:1px solid var(--glassb);border-radius:var(--r);box-shadow:var(--shadow);padding:44px 52px;max-width:860px}
.lc-paper h1{font-size:34px;margin:4px 0 0}
.lc-lead{font-size:16px;line-height:1.65;color:var(--m)}
.lc-sum{display:flex;gap:14px;margin:22px 0;padding:16px 18px;border-radius:16px;background:var(--ring);color:var(--t)}
.lc-sum .i{color:var(--acc);margin-top:2px}.lc-sum p{margin:0;line-height:1.6;font-size:15px}
.lc-toc{padding:16px 20px;border-radius:16px;border:1px solid var(--line);margin-bottom:10px}
.lc-toc ol{margin:8px 0 0;padding-left:22px;columns:2;column-gap:28px;font-size:14px;line-height:1.9}
.lc-toc a{text-decoration:none}
.lc-paper section{scroll-margin-top:90px}
.lc-paper h2{font-size:19px;margin:30px 0 10px;letter-spacing:-.01em}.lc-paper h2 span{color:var(--acc);font-family:var(--mono);margin-right:4px}
.lc-paper p,.lc-paper li{font-size:15px;line-height:1.7;color:var(--t)}
.lc-paper ul{padding-left:22px;margin:6px 0 12px}.lc-paper li{margin-bottom:6px}
.lc-end{margin-top:34px;padding-top:16px;border-top:1px solid var(--line);font-size:13px;color:var(--m) !important}
.lc-accept{position:sticky;bottom:0;margin-top:18px;z-index:5}
.lc-acc-in{display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap;padding:16px 20px;border-radius:var(--r);background:var(--solid);border:1px solid var(--line2);box-shadow:0 -12px 30px -16px rgba(0,0,0,.35);max-width:860px}
.lc-acc-in .check{font-size:14.5px !important;flex:1;min-width:260px}
.lc-foot{padding:18px 28px;text-align:center;font-size:12.5px;color:var(--m);border-top:1px solid var(--line)}
.app-foot{margin-top:36px;padding-top:18px;border-top:1px solid var(--line);display:flex;justify-content:space-between;gap:10px 18px;flex-wrap:wrap;font-size:12.5px;color:var(--m)}
.app-foot nav{display:flex;gap:14px;flex-wrap:wrap}.app-foot a{color:var(--m);text-decoration:none}.app-foot a:hover{color:var(--acc);text-decoration:underline}
.lg-legal{margin-top:12px;font-size:12.5px;color:var(--m);text-align:center;line-height:1.6}
.lg-legal a{color:var(--acc);text-decoration:none;font-weight:600}
.lg-foot .lg-copy{display:flex;flex-direction:column;align-items:flex-start;gap:4px}
.lg-copy a{color:var(--m);text-decoration:none;margin-right:10px}.lg-copy a:hover{color:var(--acc)}
html[data-style=md3] .lc-top{background:var(--md-surface);backdrop-filter:none;border-bottom:0}
html[data-style=md3] .lc-paper{background:var(--md-sc-lowest);border:0;box-shadow:var(--e1)}
html[data-style=md3] .lc-hero{background:var(--md-primary-container);color:var(--md-on-primary-container);border:0}
html[data-style=md3] .lc-sum{background:var(--md-secondary-container);color:var(--md-on-secondary-container)}
html[data-style=md3] .lc-doc{background:transparent;border-color:var(--md-outline-variant);border-radius:16px}
@media(max-width:900px){.lc-body{grid-template-columns:1fr;padding:14px}.lc-nav{position:static;flex-direction:row;flex-wrap:wrap}.lc-nh,.lc-copy{display:none}
 .lc-paper{padding:24px 20px}.lc-toc ol{columns:1}.lc-hero{flex-direction:column;align-items:flex-start;padding:20px}.lc-top{padding:10px 14px}.lc-top .btn.ghost{display:none}}
@media print{.lc-top,.lc-nav,.lc-accept,.lc-foot,.app-foot{display:none !important}.lc-body{display:block;padding:0}.lc-paper{box-shadow:none;border:0;padding:0;max-width:none}body::before,body::after{display:none}}
"""
