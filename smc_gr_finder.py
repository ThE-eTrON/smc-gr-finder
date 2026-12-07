#!/usr/bin/env python3
"""
SMC School GR-Number Finder
---------------------------
© 2026 Asterisk Technologies. All rights reserved.
Use of this software is subject to the End-User License Agreement (see smc_legal.py or About → License).

Python software (Flask + SQLite) that runs on this computer and opens in your browser
(laptop and phone layouts).

Three access levels:
  * Master          - everything, plus Users (add users, roles, reset passwords) and
                      Settings (school name, colour, logo, IP / network, dashboard)
  * Administrative  - search, add, edit, delete, import and export students
  * Local           - search and view students only
Every user can change their own password.

Built-in AI (smc_ai.py, runs on this laptop only) watches every change and raises alerts:
record edited twice, a change undone, many deletes, unusual admission age, GR number that
doesn't fit its year, possible duplicate person, new device, unusual hours / amount of work,
repeated wrong passwords … Alerts go to the 🔔 bell, pop up on screen, show on the dashboard
and (on this laptop) as Mac notifications. Master chooses who receives each alert.

First run loads the 7,256 students from data/students_seed.csv (made from
"nootan g r data.xls").

Install once:   pip3 install flask xlrd openpyxl
Run:            python3 smc_gr_finder.py
"""

import base64
import csv
import datetime as _dt
import hashlib
import io
import ipaddress
import json
import os
import re
import secrets
import shutil
import signal
import socket
import sqlite3
import plistlib
import struct
import subprocess
import sys
import tempfile
import threading
import time
import webbrowser
import zipfile
import zlib
from functools import wraps

from flask import (Flask, Response, abort, flash, g, jsonify, redirect, render_template,
                   request, session, url_for)
from jinja2 import DictLoader
from markupsafe import Markup, escape as mescape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import smc_ai as ai  # noqa: E402  (the built-in AI engine, next to this file)
import smc_ui as ui  # noqa: E402  (look & feel: icons, themes, page designs)
import smc_legal as legal  # noqa: E402  (About / version, EULA, Terms of Use, Privacy Policy)

APP_TITLE = "GR-Number Finder"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("SMC_DB", os.path.join(BASE_DIR, "smc_gr_data.db"))
SEED_CSV = os.path.join(BASE_DIR, "data", "students_seed.csv")

# Columns, in the same order as the school's XLS file
FIELDS = [
    ("grno", "GR No."),
    ("surname", "Surname"),
    ("firstname", "First Name"),
    ("lastname", "Father Name"),
    ("religion", "Religion"),
    ("subcast", "Sub-caste"),
    ("birthplace", "Birth Place"),
    ("dob", "Date of Birth"),
    ("doa", "Date of Admission"),
    ("standard_in", "Std. In"),
    ("dol", "Date of Leaving"),
    ("standard_out", "Std. Out"),
]
FIELD_KEYS = [k for k, _ in FIELDS]
STANDARDS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]
SEARCH_MODES = ["All", "Name", "Surname", "First Name", "Father Name", "GR No."]

ROLES = {"master": "Master", "admin": "Administrative", "local": "Local"}
LEVEL = {"local": 1, "admin": 2, "master": 3}
ROLE_HELP = {
    "master": "Everything, plus Users and Settings (colour, logo, IP, dashboard)",
    "admin": "Search, add, edit, delete, import and export students",
    "local": "Search and view students only",
}

DEFAULT_SETTINGS = {
    "school_name": "SMC School",
    "subtitle": "GR-Number Finder",
    "color": "#1e3a8a",
    "logo": "",          # base64 image
    "logo_type": "",
    "logo_ver": "0",
    "lan_access": "1",
    "port": "5050",
    "ip_allow": "",
    "dash_quick": "1",
    "dash_stats": "1",
    "dash_recent": "1",
    "dash_surnames": "1",
    "dash_chart": "1",        # admissions-by-year chart on the dashboard
    "dash_kpis": "1", "dash_health": "1", "dash_standards": "1", "dash_religion": "1", "dash_places": "1",
    "dash_actions": "1", "dash_status": "1", "dash_activity": "1", "dash_onthisday": "1",
    "notice": "",
    "alerts": "{}",          # alert kind -> who gets it (JSON)
    "notify_mac": "1",       # also pop up a Mac notification on this laptop
    "ai_sensitivity": "normal",
    "email_on": "0",          # email alerts switched on
    "smtp_host": "",
    "smtp_port": "465",
    "smtp_security": "ssl",   # ssl / starttls / none
    "smtp_user": "",
    "smtp_from": "",
    "app_url": "",            # address put in email links; empty = this laptop's Wi-Fi address
    "email_status": "",
    "theme": "light",         # light / dark / auto — each person can switch on their own device
    "login_layout": "split",  # split / left / full / simple
    "login_title": "Welcome back",
    "login_text": "Sign in to search and manage every student's General Register record.",
    "login_headline": "Every student's record, one search away.",
    "login_caption": "",
    "login_features": "1",
    "login_pic_ver": "0",     # the picture itself is kept in the blobs table
    "logs_access": "all",     # who opens Logs & Live Monitor: master / admin / all (Local: own activity only)
    "ai_watch_on": "1",       # alerts & AI watchdog service
    "backup_daily": "1",      # daily backup service
    "keep_awake": "0",        # keep this Mac awake while the app runs
    "ui_style": "md3",        # md3 (Google Material Design 3) / future (glass & glow)
    "md_variant": "tonal",    # Material colour scheme: tonal / vibrant / expressive / neutral
    "shape": "medium",        # corners: sharp / medium / round
    "font": "auto",           # auto (Roboto in Material 3) / roboto / system
    "density": "comfortable", # comfortable / compact
    "nav_style": "drawer",    # menu on computers: drawer (with names) / rail (icons only)
    "login_art": "school",    # built-in login artwork when there is no picture: school / books / waves
    "login_pic_pos": "center",  # which part of the login picture to keep in view
    "login_pic_fx": "none",   # picture effect: none / school / vivid / soft / bw / blur
    "login_pic_shade": "45",  # how much the picture is darkened under the text (0–80 %)
    "eula_version": "", "eula_by": "", "eula_at": "",   # who accepted which End-User License Agreement
    "usb_on": "1",            # automatic backup to a USB stick / external hard disk
    "usb_when": "both",       # both / plug / daily / manual
    "usb_time": "18:00",      # daily backup time
    "usb_gap": "6",           # when plugged in: not more often than every N hours
    "usb_what": "full",       # full (data + program) / data
    "usb_keep": "smart",      # smart / last / all
    "usb_keep_n": "30",
    "usb_encrypt": "0",       # password-protected disk image (Mac)
    "usb_only_approved": "1", # only drives approved on the USB Backup page
    "usb_verify": "1",        # re-check every copy
    "usb_alerts": "1",        # alert on success / failure / 7 days without a backup
    "usb_eject": "0",         # eject the drive when done
    "usb_folder": "SMC GR Finder Backups",
    "usb_drives": "[]",       # approved drives
    "usb_state": "{}",        # last backup per drive
}
LOGIN_ARTS = [("school", "School building", "Line drawing of a school"), ("books", "Books & cap", "Books, graduation cap and pencil"),
              ("waves", "Colour waves", "Soft abstract shapes in the school colours")]
PIC_POSITIONS = [("center", "Middle"), ("top", "Top"), ("bottom", "Bottom"), ("left", "Left"), ("right", "Right")]
PIC_EFFECTS = [("none", "Original"), ("school", "School colours"), ("vivid", "Vivid"), ("soft", "Soft & light"),
               ("bw", "Black & white"), ("blur", "Blurred")]
DASH_WIDGETS = [("dash_quick", "Quick search box"), ("dash_kpis", "Key numbers"), ("dash_stats", "Totals by standard"),
                ("dash_health", "Data health score"), ("dash_chart", "Admissions by year chart"),
                ("dash_standards", "Students by standard"), ("dash_religion", "Religion mix"), ("dash_places", "Top birth places"),
                ("dash_actions", "Quick actions"), ("dash_onthisday", "On this day"), ("dash_recent", "Recently added list"),
                ("dash_surnames", "Top surnames"), ("dash_status", "System status"), ("dash_activity", "Latest activity")]
UI_STYLES = [("md3", "Material 3", "Google style — clean, rounded, colour from your school colour"),
             ("future", "Futuristic", "Glass panels, glow and gradients")]
SHAPES = [("sharp", "Sharp", "Small, square-ish corners", 6), ("medium", "Rounded", "Google's standard corners", 16),
          ("round", "Extra round", "Soft, very round corners", 26)]
FONTS = [("auto", "Automatic (Roboto with Material 3)"), ("roboto", "Roboto — Google's font, always"),
         ("system", "This device's own font (works offline)")]
DENSITIES = [("comfortable", "Comfortable"), ("compact", "Compact — more rows on screen")]
NAV_STYLES = [("drawer", "Full menu with names"), ("rail", "Icons only (navigation rail)")]
THEMES = [("light", "Light", "Bright pages — best in daylight"), ("dark", "Dark", "Easy on the eyes at night"),
          ("auto", "Auto", "Follows each device's light / dark mode")]
LOGIN_LAYOUTS = [("split", "Picture on the right", "Form left, picture right"),
                 ("left", "Picture on the left", "Picture left, form right"),
                 ("full", "Full-screen picture", "Glass card over the picture"),
                 ("simple", "Simple card", "No picture")]
LOGS_CHOICES = [("master", "Master only", "Only Master users can open Activity Logs and the Live Monitor."),
                ("admin", "Master + Administrative", "Administrative users see everything too, but can't sign people out."),
                ("all", "Everyone", "Local users can open them too, but only see their own activity and who is online "
                                    "(no IP addresses). Master and Administrative users see everything.")]
LOGS_LEVEL = {"master": 3, "admin": 2, "all": 1}
SETTING_LABELS = {
    "school_name": "school name", "subtitle": "subtitle", "color": "colour", "logo": "logo", "theme": "theme",
    "lan_access": "Wi-Fi access", "port": "port", "ip_allow": "allowed devices", "dash_quick": "quick search",
    "dash_stats": "counts", "dash_recent": "recently added", "dash_surnames": "top surnames", "notice": "notice",
    "alerts": "who gets which alert", "notify_mac": "Mac notifications", "ai_sensitivity": "AI sensitivity",
    "email_on": "email alerts", "login_layout": "login layout", "login_title": "login heading",
    "login_text": "login welcome text", "login_headline": "login message", "login_caption": "login caption",
    "login_features": "login badges", "@login_pic": "login picture", "logs_access": "logs access",
    "ai_watch_on": "AI watchdog", "backup_daily": "daily backups", "keep_awake": "keep Mac awake",
    "login_art": "login artwork", "login_pic_pos": "picture position", "login_pic_fx": "picture effect",
    "login_pic_shade": "picture darkness", "dash_chart": "admissions chart",
    "usb_on": "USB backup", "usb_when": "USB backup timing", "usb_time": "USB backup time", "usb_gap": "USB gap",
    "usb_what": "USB backup contents", "usb_keep": "USB history", "usb_keep_n": "USB copies kept", "usb_encrypt": "USB password",
    "usb_only_approved": "approved drives only", "usb_verify": "USB check", "usb_alerts": "USB alerts", "usb_eject": "USB eject",
    "usb_folder": "USB folder",
    "ui_style": "design style", "md_variant": "Material colours", "shape": "corners", "font": "font",
    "density": "spacing", "nav_style": "menu style",
}
HIDDEN_KEYS = {"logo_type", "logo_ver", "login_pic_ver"}   # change together with a visible key
EMAIL_LEVELS = [("off", "No emails"), ("critical", "Urgent alerts only"),
                ("warning", "Warnings and urgent alerts"), ("all", "Every alert")]
SEV_RANK = {"info": 0, "warning": 1, "critical": 2}
LEVEL_MIN = {"all": 0, "warning": 1, "critical": 2}

# Every kind of alert: (key, description, who gets it by default, severity)
ALERT_KINDS = [
    ("edit_twice", "Same student record edited 2 or more times within 24 hours", "admin", "warning"),
    ("flip_flop", "A change was undone (value changed, then changed back)", "admin", "warning"),
    ("sensitive_edit", "GR No., name or date of birth of a student was changed", "admin", "info"),
    ("delete", "A student record was deleted", "admin", "warning"),
    ("mass_delete", "3 or more students deleted within 10 minutes", "all", "critical"),
    ("record_anomaly", "🤖 New / edited entry looks unusual (age, GR vs year, possible duplicate person)", "admin", "warning"),
    ("import_done", "Smart Import finished", "admin", "info"),
    ("bulk_export", "Large export (300+ students downloaded)", "master", "warning"),
    ("failed_logins", "Repeated wrong passwords from one device", "master", "critical"),
    ("new_device", "Login from a new device or IP address (the user is told too)", "master", "warning"),
    ("odd_hours", "🤖 Someone working at an unusual time for them (learned)", "master", "warning"),
    ("activity_spike", "🤖 Unusually many changes by one user in a day (learned)", "master", "warning"),
    ("access_probe", "Someone keeps opening pages they are not allowed to", "master", "warning"),
    ("blocked_device", "A blocked device tried to open the app", "master", "warning"),
    ("user_changes", "User accounts added, changed, deleted or passwords reset (the user is told too)", "master", "info"),
    ("data_merge", "🤖 AI spelling clean-up applied", "admin", "info"),
    ("restore", "A backup was restored", "admin", "warning"),
    ("usb_backup", "USB backup done / failed / overdue, or an unknown drive was plugged in", "master", "info"),
    ("data_wipe", "All data wiped, recovered or deleted for good; wrong wipe passwords", "all", "critical"),
]
AUDIENCES = [("off", "Off"), ("master", "Master only"), ("admin", "Master + Administrative"), ("all", "Everyone")]
COLOR_PRESETS = [  # (colour, name) — all dark enough for white text on buttons
    ("#1e3a8a", "Navy"), ("#1d4ed8", "Royal blue"), ("#3f51b5", "Indigo"), ("#0369a1", "Ocean"), ("#0e7490", "Cyan"),
    ("#0f766e", "Teal"), ("#047857", "Emerald"), ("#15803d", "Green"), ("#4d7c0f", "Olive"), ("#a16207", "Mustard"),
    ("#b45309", "Amber"), ("#c2410c", "Orange"), ("#b91c1c", "Red"), ("#9f1239", "Maroon"), ("#be185d", "Pink"),
    ("#a21caf", "Magenta"), ("#7c3aed", "Violet"), ("#5b21b6", "Purple"), ("#78350f", "Brown"), ("#334155", "Slate"),
    ("#1f2937", "Graphite"), ("#000000", "Black")]


# ================================================================ helpers
def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    return salt, hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 120_000).hex()


def clean(v):
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return " ".join(str(v).split())


def lighten(hex_color, amount=0.18):
    h = hex_color.lstrip("#")
    r, gg, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    mix = lambda c: round(c + (255 - c) * amount)
    return "#%02x%02x%02x" % (mix(r), mix(gg), mix(b))


def lan_ip():
    """This computer's address on the local Wi-Fi / network (no data is sent)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def parse_ip_rules(text):
    """Allowed IPs: one per line / comma. 192.168.0.25 · 192.168.0.* · 192.168.0.0/24"""
    rules, bad = [], []
    for r in re.split(r"[\s,]+", text or ""):
        if not r:
            continue
        try:
            if "/" in r:
                ipaddress.ip_network(r, strict=False)
            elif "*" in r:
                if not re.fullmatch(r"(\d{1,3}\.){1,3}\*", r):
                    raise ValueError
            else:
                ipaddress.ip_address(r)
            rules.append(r)
        except ValueError:
            bad.append(r)
    return rules, bad


def ip_allowed(ip, rules):
    if not rules or ip in ("127.0.0.1", "::1"):
        return True
    for r in rules:
        try:
            if "/" in r and ipaddress.ip_address(ip) in ipaddress.ip_network(r, strict=False):
                return True
        except ValueError:
            pass
        if r.endswith("*") and ip.startswith(r[:-1]):
            return True
        if r == ip:
            return True
    return False


# ================================================================ data cleaning & validation
# Every new or edited entry must be "perfect": all required fields present, real dates in a
# sensible order, valid standards. Messy input is cleaned up automatically where it can be.
REQUIRED = ["grno", "surname", "firstname", "lastname", "dob", "doa", "standard_in"]
DATE_FIELDS = ["dob", "doa", "dol"]
NAME_FIELDS = ["surname", "firstname", "lastname"]
DIGITS = str.maketrans("૦૧૨૩૪૫૬૭૮૯०१२३४५६७८९", "01234567890123456789")  # Gujarati / Hindi digits
MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
WORD_NUM = {w: i for i, w in enumerate(
    ["first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth", "eleventh",
     "twelfth"], 1)}
WORD_NUM.update({w: i for i, w in enumerate(
    ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"], 1)})
TITLES = {"mr", "mrs", "ms", "miss", "kum", "ku", "km", "kumari", "shri", "shree", "smt", "master", "mast"}


class Bad(ValueError):
    pass


def to_text(v):
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    if isinstance(v, (_dt.datetime, _dt.date)):
        return v.strftime("%d/%m/%Y")
    return " ".join(str(v).translate(DIGITS).split())


def fmt_date(d):          # register format, same as the original XLS: M/D/YYYY
    return f"{d.month}/{d.day}/{d.year}" if d else ""


def norm_date(v, order="dmy"):
    """Read almost any date: Excel dates/serials, 15/06/2019, 2019-06-15, 15-Jun-19, June 15 2019 ..."""
    if v is None or to_text(v) == "":
        return None
    if isinstance(v, _dt.datetime):
        return v.date()
    if isinstance(v, _dt.date):
        return v
    s = to_text(v).lower().replace(",", " ").strip()
    if re.fullmatch(r"\d{4,5}(\.\d+)?", s) and 1000 < float(s) < 80000:      # Excel serial number
        return _dt.date(1899, 12, 30) + _dt.timedelta(days=int(float(s)))
    s = re.sub(r"(\d)(st|nd|rd|th)\b", r"\1", s)
    mo = None
    if m := re.fullmatch(r"(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})(?:[ t].*)?", s):
        y, mo, d = map(int, m.groups())
    elif m := re.fullmatch(r"(\d{1,2})[-/. ]+([a-z]{3,9})\.?[-/. ]+(\d{2,4})", s):
        d, mo, y = int(m[1]), MONTHS.get(m[2][:3]), int(m[3])
    elif m := re.fullmatch(r"([a-z]{3,9})\.?[-/. ]+(\d{1,2})[-/. ]+(\d{2,4})", s):
        mo, d, y = MONTHS.get(m[1][:3]), int(m[2]), int(m[3])
    elif m := re.fullmatch(r"(\d{1,2})[-/.](\d{1,2})[-/.](\d{2,4})(?: .*)?", s):
        a, b, y = map(int, m.groups())
        d, mo = (a, b) if order == "dmy" else (b, a)
    if not mo:
        raise Bad(f"Can't read date '{to_text(v)}'")
    if y < 100:
        y += 2000 if y <= _dt.date.today().year % 100 else 1900
    try:
        return _dt.date(y, mo, d)
    except ValueError:
        raise Bad(f"'{to_text(v)}' is not a real date")


def guess_date_order(values):
    """DD/MM or MM/DD? Look for a part bigger than 12. Default DD/MM (India)."""
    dmy = mdy = 0
    for v in values:
        if m := re.fullmatch(r"(\d{1,2})[-/.](\d{1,2})[-/.]\d{2,4}(?: .*)?", to_text(v)):
            a, b = int(m[1]), int(m[2])
            dmy += a > 12
            mdy += b > 12
    return "mdy" if mdy > dmy else "dmy"


def parse_stored_date(s):
    try:
        return norm_date(s, "mdy")
    except Bad:
        return None


def norm_std(v):
    s = to_text(v).upper()
    if not s:
        return ""
    s = re.sub(r"^(STANDARD|STD|CLASS|GRADE)\.?\s*[-:]?\s*", "", s)
    s = re.sub(r"[\s.\-:]", "", s)
    s = re.sub(r"^(\d+)(ST|ND|RD|TH)$", r"\1", s)
    if s in STANDARDS:
        return s
    if s.isdigit() and 1 <= int(s) <= 12:
        return STANDARDS[int(s) - 1]
    if s.lower() in WORD_NUM:
        return STANDARDS[WORD_NUM[s.lower()] - 1]
    raise Bad(f"'{to_text(v)}' is not a standard (I–XII or 1–12)")


def norm_name(v):
    s = to_text(v)
    if not s:
        return ""
    if re.search(r"\d", s):
        raise Bad(f"'{s}' has numbers in it")
    words = [w.strip(".'-") for w in re.split(r"[\s_]+", re.sub(r"[^\w\s.'-]", " ", s))]
    words = [w for w in words if w and w.lower() not in TITLES]
    return " ".join(w[:1].upper() + w[1:].lower() for w in words)


def norm_text(v):
    s = re.sub(r"\s+", " ", re.sub(r"[^\w\s./()'-]", " ", to_text(v))).strip()
    return " ".join(w[:1].upper() + w[1:].lower() if w.isalpha() else w for w in s.split())


def norm_grno(v):
    s = to_text(v)
    s = re.sub(r"^g\.?\s*r\.?\s*(no\.?|number|num)?\s*[:#-]?\s*", "", s, flags=re.I).replace(" ", "")
    if not s:
        return ""
    if not re.fullmatch(r"[A-Za-z0-9/-]{1,15}", s) or not re.search(r"\d", s):
        raise Bad(f"'{to_text(v)}' is not a valid GR number")
    return s


def check_record(raw, order="dmy"):
    """Clean one student and list every problem. order: 'dmy' / 'mdy', or a dict per date field.
    Returns (record ready for the database, {field: problem}). A record is perfect when problems is empty."""
    rec, errs, dates = {}, {}, {}
    for k in FIELD_KEYS:
        v = raw.get(k)
        try:
            if k == "grno":
                rec[k] = norm_grno(v)
            elif k in NAME_FIELDS:
                rec[k] = norm_name(v)
            elif k in DATE_FIELDS:
                d = norm_date(v, order.get(k, "dmy") if isinstance(order, dict) else order)
                dates[k] = d
                rec[k] = fmt_date(d)
            elif k.startswith("standard"):
                rec[k] = norm_std(v)
            else:
                rec[k] = norm_text(v)
        except Bad as e:
            errs[k] = str(e)
            rec[k] = to_text(v)
    for k in REQUIRED:
        if not rec[k] and k not in errs:
            errs[k] = "Required"
    for k in NAME_FIELDS:
        if rec[k] and k not in errs and len(rec[k].replace(" ", "")) < 2:
            errs[k] = "Too short"
    today = _dt.date.today()
    dob, doa, dol = dates.get("dob"), dates.get("doa"), dates.get("dol")
    if dob and not (_dt.date(1900, 1, 1) <= dob <= today):
        errs["dob"] = "Birth date is not realistic"
    if doa and doa > today + _dt.timedelta(days=60):
        errs["doa"] = "Admission date is in the future"
    if dob and doa and "dob" not in errs and "doa" not in errs:
        age = (doa - dob).days / 365.25
        if age < 2:
            errs["doa"] = f"Admitted at age {max(age, 0):.1f}? Check birth / admission dates"
        elif age > 25:
            errs["doa"] = f"Admitted at age {age:.0f}? Check birth / admission dates"
    if dol and doa and dol < doa and "doa" not in errs:
        errs["dol"] = "Leaving date is before admission date"
    if dol and dol > today + _dt.timedelta(days=60):
        errs["dol"] = "Leaving date is in the future"
    si, so = rec["standard_in"], rec["standard_out"]
    if si in STANDARDS and so in STANDARDS and STANDARDS.index(so) < STANDARDS.index(si):
        errs["standard_out"] = "Leaving standard is lower than admission standard"
    return rec, errs


# ---------------------------------------------------------------- smart import: reading & detection
FIELD_SYNONYMS = [  # checked in this order; header text is compared without spaces/punctuation
    ("dol", ["dol", "dateofleaving", "leavingdate", "dateleft", "leftdate", "lcdate", "schoolleavingdate",
             "dateofleavingschool", "leavingdt"]),
    ("doa", ["doa", "dateofadmission", "admissiondate", "admdate", "dateofjoining", "joiningdate",
             "admissiondt", "admdt", "doj"]),
    ("dob", ["dob", "dateofbirth", "birthdate", "bdate", "birthdt", "janmatarikh"]),
    ("standard_out", ["standardout", "stdout", "leavingstandard", "leavingclass", "classleft", "classout",
                      "leftclass", "classatleaving", "stdleft", "standardleft", "leavingstd"]),
    ("standard_in", ["standardin", "stdin", "admissionclass", "admissionstd", "admissionstandard",
                     "classofadmission", "admittedclass", "admittedin", "classin", "standard", "std",
                     "class", "grade"]),
    ("grno", ["grno", "grnumber", "generalregisterno", "generalregisternumber", "generalregister", "grnum",
              "gr", "grn", "registerno", "regno", "registrationno", "admissionno", "admno",
              "admissionnumber"]),
    ("lastname", ["fathername", "fathersname", "father", "fathersfullname", "middlename", "guardianname",
                  "parentname", "parent", "guardian", "pitanunaam"]),
    ("surname", ["surname", "familyname", "lastname", "atak", "sname"]),
    ("firstname", ["firstname", "studentfirstname", "givenname", "fname", "childname"]),
    ("fullname", ["fullname", "studentname", "nameofstudent", "nameofthestudent", "studentfullname", "name",
                  "nameofpupil", "pupilname", "studentsname"]),
    ("religion", ["religion", "dharma", "religon"]),
    ("subcast", ["subcaste", "subcast", "caste", "cast", "jati", "community"]),
    ("birthplace", ["birthplace", "placeofbirth", "pob", "birthcity", "bplace", "birthvillage",
                    "nativeplace", "placeofbirthvillage"]),
]
SERIAL_HEADERS = {"srno", "sno", "sr", "serialno", "serial", "no", "rollno", "roll", "slno", "index", "kramank"}
MAP_CHOICES = [("ignore", "— Ignore —")] + FIELDS[:4] + [("fullname", "Full name (auto-split)")] + FIELDS[4:]


def header_key(v):
    return re.sub(r"[^a-z]", "", to_text(v).lower())


def field_for_header(h, school_format=False):
    if not h:
        return None
    if school_format and h == "lastname":
        return "lastname"          # the school's own file uses "lastname" for the father's name
    for field, syns in FIELD_SYNONYMS:
        if h in syns:
            return field
    for field, syns in FIELD_SYNONYMS:
        if any(len(s) >= 5 and s in h for s in syns):
            return field
    return None


def read_grid(name, data):
    """Read every cell of the biggest sheet (dates stay dates). Returns (rows, sheet name)."""
    ext = os.path.splitext(name)[1].lower()
    if ext in (".csv", ".txt"):
        text = data.decode("utf-8-sig", errors="replace")
        try:
            dialect = csv.Sniffer().sniff(text[:5000], delimiters=",;\t|")
        except csv.Error:
            dialect = csv.excel
        rows, sheet = list(csv.reader(io.StringIO(text), dialect)), "CSV"
    elif ext == ".xls":
        import xlrd
        book = xlrd.open_workbook(file_contents=data)
        sh = max(book.sheets(), key=lambda s: s.nrows)
        rows = [[xlrd.xldate_as_datetime(sh.cell_value(r, c), book.datemode)
                 if sh.cell_type(r, c) == xlrd.XL_CELL_DATE else sh.cell_value(r, c)
                 for c in range(sh.ncols)] for r in range(sh.nrows)]
        sheet = sh.name
    elif ext in (".xlsx", ".xlsm"):
        import openpyxl
        wb = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)
        sh = max(wb.worksheets, key=lambda s: s.max_row or 0)
        rows, sheet = [list(r) for r in sh.iter_rows(values_only=True)], sh.title
    else:
        raise ValueError("Please choose an Excel (.xls, .xlsx) or .csv file")
    rows = [[None if to_text(c) == "" else c for c in r] for r in rows]
    while rows and not any(rows[-1]):
        rows.pop()
    width = max((max((i + 1 for i, c in enumerate(r) if c is not None), default=0) for r in rows), default=0)
    return [list(r[:width]) + [None] * (width - len(r[:width])) for r in rows], sheet


def detect_layout(grid, known_surnames):
    """Find the header row and which column holds what. Returns (header_index, {col: field}, name_order)."""
    best, header = 0, -1
    for r, row in enumerate(grid[:25]):
        keys = [header_key(c) for c in row]
        score = len({f for f in (field_for_header(k) for k in keys) if f})
        if score > best:
            best, header = score, r
    if best < 2:
        header = -1
    mapping = {}
    if header >= 0:
        keys = [header_key(c) for c in grid[header]]
        school = "surname" in keys and "lastname" in keys
        for c, k in enumerate(keys):
            f = field_for_header(k, school)
            if f and f not in mapping.values():
                mapping[c] = f
    data = grid[header + 1:][:300]
    cols = len(grid[0]) if grid else 0
    # look at the cells themselves for columns we could not name
    date_cols, std_cols = [], []
    for c in range(cols):
        if c in mapping:
            continue
        if header >= 0 and header_key(grid[header][c]) in SERIAL_HEADERS:
            continue
        vals = [row[c] for row in data if row[c] is not None]
        if len(vals) < 3:
            continue
        nums = [to_text(v) for v in vals]
        if all(n.isdigit() for n in nums) and int(nums[0]) <= 1 and sum(int(b) - int(a) == 1 for a, b in zip(nums, nums[1:])) >= 0.8 * (len(nums) - 1):
            continue   # 1, 2, 3, 4 … is a serial / roll number column
        def ratio(fn):
            ok = 0
            for v in vals:
                try:
                    ok += bool(fn(v))
                except Bad:
                    pass
            return ok / len(vals)
        texts = [to_text(v) for v in vals]
        if ratio(lambda v: isinstance(v, (_dt.date, _dt.datetime)) or (
                re.search(r"[-/.\s]", to_text(v)) and norm_date(v))) >= 0.7:
            ds = sorted(d for d in (parse_any_date(v) for v in vals) if d)
            date_cols.append((ds[len(ds) // 2] if ds else _dt.date.max, c))
        elif ratio(lambda v: len(to_text(v)) <= 10 and norm_std(v)) >= 0.8:
            std_cols.append(c)
        elif ("grno" not in mapping.values() and ratio(lambda v: re.fullmatch(r"\d{1,8}", to_text(v)))
              >= 0.9 and len(set(texts)) >= 0.9 * len(texts)):
            mapping[c] = "grno"
        elif "fullname" not in mapping.values() and "firstname" not in mapping.values() and ratio(
                lambda v: re.fullmatch(r"[^\d]+( [^\d]+){1,4}", to_text(v))) >= 0.8:
            mapping[c] = "fullname"
    for f, (_, c) in zip([f for f in DATE_FIELDS if f not in mapping.values()], sorted(date_cols)):
        mapping[c] = f
    for f, c in zip([f for f in ("standard_in", "standard_out") if f not in mapping.values()], std_cols):
        mapping[c] = f
    # full names: "Patel Vivek Chandrakant" (surname first) or "Vivek Chandrakant Patel"?
    order = "sff"
    if "fullname" in mapping.values():
        c = next(k for k, v in mapping.items() if v == "fullname")
        first = last = 0
        for row in data:
            parts = to_text(row[c]).lower().split()
            if len(parts) >= 2:
                first += parts[0] in known_surnames
                last += parts[-1] in known_surnames
        order = "ffs" if last > first else "sff"
    return header, mapping, order


def parse_any_date(v):
    try:
        return norm_date(v, "dmy")
    except Bad:
        return None


def split_full_name(name, order):
    parts = norm_name(name).split() if not re.search(r"\d", to_text(name)) else to_text(name).split()
    if not parts:
        return {}
    if order == "ffs":
        first, surname, father = parts[0], parts[-1] if len(parts) > 1 else "", " ".join(parts[1:-1])
    else:
        surname, first, father = parts[0], parts[1] if len(parts) > 1 else "", " ".join(parts[2:])
    return {"surname": surname, "firstname": first, "lastname": father}


# ================================================================ database
class Database:
    """Every thread (each web request, the email sender, the backup timer) gets its OWN connection.
    Sharing one SQLite connection between threads crashed the app (segmentation fault)."""

    def __init__(self, path):
        self.path = path
        self._local = threading.local()
        self.lock = threading.RLock()      # one writer at a time
        self.version = 0                   # goes up whenever student data changes (AI re-learns)
        self.conn.execute("PRAGMA journal_mode=WAL")   # many readers + one writer at the same time
        self._create()

    @property
    def conn(self):
        c = getattr(self._local, "c", None)
        if c is None:
            c = sqlite3.connect(self.path, timeout=20)
            c.row_factory = sqlite3.Row
            c.execute("PRAGMA busy_timeout=20000")
            self._local.c = c
        return c

    def _create(self):
        c = self.conn
        c.execute("""CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            grno TEXT, surname TEXT, firstname TEXT, lastname TEXT,
            religion TEXT, subcast TEXT, birthplace TEXT,
            dob TEXT, doa TEXT, standard_in TEXT, dol TEXT, standard_out TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
        c.execute("CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, salt TEXT, pwhash TEXT)")
        c.execute("CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT)")
        c.execute("""CREATE TABLE IF NOT EXISTS activity (
            id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT DEFAULT (datetime('now','localtime')),
            username TEXT, role TEXT, ip TEXT, action TEXT, detail TEXT)""")
        c.execute("CREATE INDEX IF NOT EXISTS idx_act ON activity(action)")
        acols = [r[1] for r in c.execute("PRAGMA table_info(activity)")]
        for col in ("ref", "meta", "device"):
            if col not in acols:
                c.execute(f"ALTER TABLE activity ADD COLUMN {col} TEXT")
        c.execute("CREATE INDEX IF NOT EXISTS idx_act_ref ON activity(ref)")
        c.execute("""CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT DEFAULT (datetime('now','localtime')),
            kind TEXT, severity TEXT, title TEXT, body TEXT, link TEXT, audience TEXT, username TEXT, dkey TEXT)""")
        c.execute("CREATE TABLE IF NOT EXISTS notif_reads (nid INTEGER, username TEXT, PRIMARY KEY (nid, username))")
        c.execute("CREATE INDEX IF NOT EXISTS idx_grno ON students(grno)")
        cols = [r[1] for r in c.execute("PRAGMA table_info(users)")]
        if "role" not in cols:  # upgrade from the single-login version
            c.execute("ALTER TABLE users ADD COLUMN role TEXT DEFAULT 'local'")
            c.execute("ALTER TABLE users ADD COLUMN active INTEGER DEFAULT 1")
            c.execute("ALTER TABLE users ADD COLUMN last_login TEXT")
            c.execute("UPDATE users SET role='master'")
            for name, pw, role in [("office", "office123", "admin"), ("staff", "staff123", "local")]:
                c.execute("INSERT OR IGNORE INTO users (username,salt,pwhash,role,active) VALUES (?,?,?,?,1)",
                          (name, *hash_password(pw), role))
        if not c.execute("SELECT 1 FROM users").fetchone():
            c.execute("INSERT INTO users (username,salt,pwhash,role,active) VALUES (?,?,?,?,1)",
                      ("admin", *hash_password("admin123"), "master"))
        c.execute("""CREATE TABLE IF NOT EXISTS blobs (key TEXT PRIMARY KEY, mime TEXT, data BLOB,
            ts TEXT DEFAULT (datetime('now','localtime')))""")             # pictures: login picture, profile photos
        c.execute("""CREATE TABLE IF NOT EXISTS settings_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT DEFAULT (datetime('now','localtime')),
            username TEXT, what TEXT, old TEXT, new TEXT)""")              # so every settings change can be undone
        ucols = [r[1] for r in c.execute("PRAGMA table_info(users)")]
        if "email" not in ucols:
            c.execute("ALTER TABLE users ADD COLUMN email TEXT")
            c.execute("ALTER TABLE users ADD COLUMN email_level TEXT DEFAULT 'warning'")
        if not c.execute("SELECT 1 FROM settings WHERE key='secret'").fetchone():
            c.execute("INSERT INTO settings VALUES ('secret', ?)", (secrets.token_hex(32),))
        c.commit()

    # ---- settings
    def secret(self):
        return self.conn.execute("SELECT value FROM settings WHERE key='secret'").fetchone()[0]

    def settings(self):
        s = dict(DEFAULT_SETTINGS)
        s.update({r["key"]: r["value"] for r in self.conn.execute("SELECT key, value FROM settings")
                  if r["key"] not in ("secret", "smtp_password", "usb_password", "wipe_pw")})
        return s

    def secret_setting(self, key):
        r = self.conn.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        return r[0] if r else ""

    def smtp_password(self):
        r = self.conn.execute("SELECT value FROM settings WHERE key='smtp_password'").fetchone()
        return r[0] if r else ""

    def set_email(self, username, email, level):
        with self.lock:
            self.conn.execute("UPDATE users SET email=?, email_level=? WHERE username=?", (email, level, username))
            self.conn.commit()

    def notification(self, nid):
        return self.conn.execute("SELECT * FROM notifications WHERE id=?", (nid,)).fetchone()

    def save_settings(self, values):
        with self.lock:
            self.conn.executemany("INSERT OR REPLACE INTO settings VALUES (?,?)", list(values.items()))
            self.conn.commit()

    # ---- pictures (kept out of settings so pages stay fast)
    def blob(self, key):
        return self.conn.execute("SELECT * FROM blobs WHERE key=?", (key,)).fetchone()

    def set_blob(self, key, mime, data):
        with self.lock:
            self.conn.execute("INSERT OR REPLACE INTO blobs (key, mime, data, ts) VALUES (?,?,?,datetime('now','localtime'))",
                              (key, mime, data))
            self.conn.commit()

    def del_blob(self, key):
        with self.lock:
            self.conn.execute("DELETE FROM blobs WHERE key=?", (key,))
            self.conn.commit()

    def avatar_versions(self):
        return {r[0][7:]: re.sub(r"\D", "", r[1] or "") for r in
                self.conn.execute("SELECT key, ts FROM blobs WHERE key LIKE 'avatar:%'")}

    # ---- settings with history (undo)
    def _get_raw(self, k):
        if k.startswith("@"):            # "@name" = a picture in the blobs table, stored as JSON [mime, base64]
            r = self.blob(k[1:])
            return json.dumps([r["mime"], base64.b64encode(r["data"]).decode()]) if r else ""
        r = self.conn.execute("SELECT value FROM settings WHERE key=?", (k,)).fetchone()
        return r[0] if r else DEFAULT_SETTINGS.get(k, "")

    def _put_raw(self, k, v):
        if k.startswith("@"):
            if v:
                mime, b64 = json.loads(v)
                self.conn.execute("INSERT OR REPLACE INTO blobs (key, mime, data, ts) VALUES "
                                  "(?,?,?,datetime('now','localtime'))", (k[1:], mime, base64.b64decode(b64)))
            else:
                self.conn.execute("DELETE FROM blobs WHERE key=?", (k[1:],))
        else:
            self.conn.execute("INSERT OR REPLACE INTO settings VALUES (?,?)", (k, v))

    def change_settings(self, values, username, what):
        """Save settings AND remember the old values, so the change can be undone later.
        Returns the keys that really changed."""
        with self.lock:
            old, new = {}, {}
            for k, v in values.items():
                before = self._get_raw(k)
                if before != v:
                    old[k], new[k] = before, v
                    self._put_raw(k, v)
            if old:
                self.conn.execute("INSERT INTO settings_history (username, what, old, new) VALUES (?,?,?,?)",
                                  (username, what[:300], json.dumps(old), json.dumps(new)))
                self.conn.execute("DELETE FROM settings_history WHERE id <= (SELECT MAX(id) - 60 FROM settings_history)")
            self.conn.commit()
            return list(old)

    def settings_history(self, n=40):
        out = []
        for r in self.conn.execute("SELECT id, ts, username, what, old FROM settings_history ORDER BY id DESC LIMIT ?", (n,)):
            keys = [k for k in json.loads(r["old"]) if k not in HIDDEN_KEYS]
            out.append(dict(id=r["id"], ts=r["ts"], username=r["username"], what=r["what"],
                            keys=", ".join(dict.fromkeys(SETTING_LABELS.get(k, k.replace("_", " ")) for k in keys)) or "—"))
        return out

    def revert_target(self, hid):
        """The values that were in place just before change `hid` (undoing it and everything after it)."""
        target = {}
        for r in self.conn.execute("SELECT old FROM settings_history WHERE id >= ? ORDER BY id DESC", (hid,)):
            target.update(json.loads(r["old"]))
        return target

    def history_entry(self, hid):
        return self.conn.execute("SELECT * FROM settings_history WHERE id=?", (hid,)).fetchone()

    def latest_history_id(self):
        r = self.conn.execute("SELECT MAX(id) FROM settings_history").fetchone()
        return r[0] if r else None

    # ---- users
    def user(self, username):
        return self.conn.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()

    def users(self):
        return self.conn.execute(
            "SELECT * FROM users ORDER BY CASE role WHEN 'master' THEN 1 WHEN 'admin' THEN 2 ELSE 3 END, "
            "username").fetchall()

    def check_login(self, username, password):
        u = self.user(username.strip())
        if u and u["active"] and secrets.compare_digest(hash_password(password, u["salt"])[1], u["pwhash"]):
            return u
        return None

    # ---- activity log
    def log(self, username, role, ip, action, detail="", ref=None, meta=None, device=""):
        with self.lock:
            cur = self.conn.execute(
                "INSERT INTO activity (username, role, ip, action, detail, ref, meta, device) VALUES (?,?,?,?,?,?,?,?)",
                (username, role, ip, action, detail[:1000], None if ref is None else str(ref),
                 json.dumps(meta) if meta else None, device))
            if action == "Login":
                self.conn.execute("UPDATE users SET last_login=datetime('now','localtime') WHERE username=?",
                                  (username,))
            self.conn.execute("DELETE FROM activity WHERE id < (SELECT MAX(id) - 50000 FROM activity)")
            self.conn.commit()
            return cur.lastrowid

    def q(self, sql, *params):
        return self.conn.execute(sql, params).fetchall()

    # ---- notifications
    VISIBLE = ("(n.audience='all' OR (n.audience='admin' AND :lvl>=2) OR (n.audience='master' AND :lvl>=3) "
               "OR n.username=:me)")

    def add_notification(self, kind, severity, title, body, link, audience, username, dkey):
        with self.lock:
            if dkey and self.conn.execute(
                    "SELECT 1 FROM notifications WHERE dkey=? AND ts >= datetime('now','localtime','-6 hours')",
                    (dkey,)).fetchone():
                return None
            cur = self.conn.execute(
                "INSERT INTO notifications (kind, severity, title, body, link, audience, username, dkey) "
                "VALUES (?,?,?,?,?,?,?,?)", (kind, severity, title, body[:600], link, audience, username, dkey))
            self.conn.execute("DELETE FROM notifications WHERE id < (SELECT MAX(id) - 5000 FROM notifications)")
            self.conn.commit()
            return cur.lastrowid

    def notifications_for(self, me, lvl, only_unread=False, after=0, limit=200):
        sql = (f"SELECT n.*, (r.nid IS NOT NULL) AS seen FROM notifications n LEFT JOIN notif_reads r "
               f"ON r.nid=n.id AND r.username=:me WHERE {self.VISIBLE} AND n.id > :after"
               + (" AND r.nid IS NULL" if only_unread else "") + " ORDER BY n.id DESC LIMIT :lim")
        return self.conn.execute(sql, dict(me=me, lvl=lvl, after=after, lim=limit)).fetchall()

    def unread_count(self, me, lvl):
        return self.conn.execute(
            f"SELECT COUNT(*) FROM notifications n WHERE {self.VISIBLE} AND NOT EXISTS "
            "(SELECT 1 FROM notif_reads r WHERE r.nid=n.id AND r.username=:me)", dict(me=me, lvl=lvl)).fetchone()[0]

    def mark_read(self, me, lvl, ids=None):
        with self.lock:
            if ids is None:
                ids = [r[0] for r in self.conn.execute(
                    f"SELECT id FROM notifications n WHERE {self.VISIBLE}", dict(me=me, lvl=lvl))]
            self.conn.executemany("INSERT OR IGNORE INTO notif_reads VALUES (?,?)", [(i, me) for i in ids])
            self.conn.commit()

    def activity(self, text="", action="", user="", limit=500):
        where, params = [], []
        if action:
            where.append("action=?")
            params.append(action)
        if user:
            where.append("username=?")
            params.append(user)
        for w in text.lower().split():
            where.append("LOWER(username||' '||ip||' '||action||' '||detail) LIKE ?")
            params.append(f"%{w}%")
        sql = "FROM activity" + (" WHERE " + " AND ".join(where) if where else "")
        total = self.conn.execute("SELECT COUNT(*) " + sql, params).fetchone()[0]
        rows = self.conn.execute("SELECT * " + sql + " ORDER BY id DESC" + (f" LIMIT {int(limit)}" if limit else ""),
                                 params).fetchall()
        return total, rows

    def activity_choices(self):
        return ([r[0] for r in self.conn.execute("SELECT DISTINCT action FROM activity ORDER BY action")],
                [r[0] for r in self.conn.execute("SELECT DISTINCT username FROM activity ORDER BY username")])

    def monitor_data(self, user=None):
        """Live monitor numbers. With `user`, only that person's own activity (for Local users)."""
        c = self.conn
        if user:
            today = {r[0]: r[1] for r in c.execute(
                "SELECT action, COUNT(*) FROM activity WHERE ts >= date('now','localtime') AND username=? "
                "GROUP BY action", (user,))}
            feed = [dict(r) for r in c.execute("SELECT * FROM activity WHERE username=? ORDER BY id DESC LIMIT 60", (user,))]
            return today, [], [], feed
        today = {r[0]: r[1] for r in c.execute(
            "SELECT action, COUNT(*) FROM activity WHERE ts >= date('now','localtime') GROUP BY action")}
        alerts = [dict(r) for r in c.execute(
            "SELECT ip, COUNT(*) n, MAX(ts) last, GROUP_CONCAT(DISTINCT username) users FROM activity "
            "WHERE action='Login failed' AND ts >= datetime('now','localtime','-1 hour') "
            "GROUP BY ip HAVING n >= 3 ORDER BY n DESC")]
        blocked = [dict(r) for r in c.execute(
            "SELECT ip, COUNT(*) n, MAX(ts) last FROM activity WHERE action='Blocked device' "
            "AND ts >= datetime('now','localtime','-1 day') GROUP BY ip ORDER BY last DESC")]
        feed = [dict(r) for r in c.execute("SELECT * FROM activity ORDER BY id DESC LIMIT 40")]
        return today, alerts, blocked, feed

    def login_log(self, n=60):
        return self.conn.execute("SELECT * FROM activity WHERE action IN ('Login','Login failed') "
                                 "ORDER BY id DESC LIMIT ?", (n,)).fetchall()

    def add_user(self, username, password, role):
        with self.lock:
            self.conn.execute("INSERT INTO users (username,salt,pwhash,role,active) VALUES (?,?,?,?,1)",
                              (username, *hash_password(password), role))
            self.conn.commit()

    def set_user(self, username, role, active):
        with self.lock:
            self.conn.execute("UPDATE users SET role=?, active=? WHERE username=?", (role, int(active), username))
            self.conn.commit()

    def set_password(self, username, password):
        with self.lock:
            self.conn.execute("UPDATE users SET salt=?, pwhash=? WHERE username=?",
                              (*hash_password(password), username))
            self.conn.commit()

    def delete_user(self, username):
        with self.lock:
            self.conn.execute("DELETE FROM users WHERE username=?", (username,))
            self.conn.commit()

    def active_masters(self):
        return [r["username"] for r in
                self.conn.execute("SELECT username FROM users WHERE role='master' AND active=1")]

    # ---- students
    def count(self):
        return self.conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]

    def insert_many(self, rows):
        q = f"INSERT INTO students ({','.join(FIELD_KEYS)}) VALUES ({','.join('?' * len(FIELD_KEYS))})"
        with self.lock:
            before = self.conn.execute("SELECT COALESCE(MAX(id), 0) FROM students").fetchone()[0]
            self.conn.executemany(q, [[clean(r.get(k, "")) for k in FIELD_KEYS] for r in rows])
            self.conn.commit()
            self.version += 1
            return [r[0] for r in self.conn.execute("SELECT id FROM students WHERE id > ? ORDER BY id", (before,))]

    def merge_spelling(self, field, raws, canon):
        assert field in ai.SPELL_FIELDS
        with self.lock:
            cur = self.conn.execute(f"UPDATE students SET {field}=? WHERE {field} IN ({','.join('?' * len(raws))})",
                                    [canon] + list(raws))
            self.conn.commit()
            self.version += 1
            return cur.rowcount

    def update(self, sid, rec):
        sets = ",".join(f"{k}=?" for k in FIELD_KEYS)
        with self.lock:
            self.conn.execute(f"UPDATE students SET {sets} WHERE id=?",
                              [clean(rec.get(k, "")) for k in FIELD_KEYS] + [sid])
            self.conn.commit()
            self.version += 1

    def delete(self, sid):
        with self.lock:
            self.conn.execute("DELETE FROM students WHERE id=?", (sid,))
            self.conn.commit()
            self.version += 1

    def get(self, sid):
        return self.conn.execute("SELECT * FROM students WHERE id=?", (sid,)).fetchone()

    def find_gr(self, grno, exclude_id=None):
        return self.conn.execute(
            "SELECT * FROM students WHERE TRIM(grno)=? AND id IS NOT ? LIMIT 1",
            (clean(grno), exclude_id)).fetchone()

    def gr_index(self):
        out = {}
        for r in self.conn.execute("SELECT id, TRIM(grno) g, firstname, surname FROM students ORDER BY id"):
            out.setdefault(r["g"], dict(r))
        return out

    def known_surnames(self):
        return {r[0] for r in self.conn.execute(
            "SELECT LOWER(TRIM(surname)) s FROM students WHERE s<>'' GROUP BY s ORDER BY COUNT(*) DESC LIMIT 400")}

    def all_students(self):
        return self.conn.execute("SELECT * FROM students ORDER BY id").fetchall()

    def search(self, text="", mode="All", standard="", limit=500, extra=None):
        where, params = [], []
        for k, col in (("birth_year", "dob"), ("adm_year", "doa"), ("left_year", "dol")):
            if (extra or {}).get(k):
                where.append(f"TRIM({col}) LIKE ?")
                params.append("%/" + extra[k])
        if (extra or {}).get("place"):
            where.append("LOWER(birthplace) LIKE ?")
            params.append(f"%{extra['place']}%")
        text = text.strip()
        names = ("LOWER(COALESCE(firstname,'')||' '||COALESCE(lastname,'')||' '"
                 "||COALESCE(surname,''))")
        if mode == "GR No.":
            if text:
                where.append("TRIM(grno) LIKE ?")
                params.append(text + "%")
        else:
            col = {
                "All": names + "||' '||LOWER(COALESCE(grno,''))||' '||LOWER(COALESCE(birthplace,''))",
                "Name": names,
                "Surname": "LOWER(COALESCE(surname,''))",
                "First Name": "LOWER(COALESCE(firstname,''))",
                "Father Name": "LOWER(COALESCE(lastname,''))",
            }.get(mode, names)
            for w in text.lower().split():  # every word must match, in any order
                where.append(f"{col} LIKE ?")
                params.append(f"%{w}%")
        if standard:
            where.append("(standard_in=? OR standard_out=?)")
            params += [standard, standard]
        base = "FROM students" + (" WHERE " + " AND ".join(where) if where else "")
        total = self.conn.execute("SELECT COUNT(*) " + base, params).fetchone()[0]
        sql = "SELECT * " + base + " ORDER BY LOWER(surname), LOWER(firstname)"
        if limit:
            sql += f" LIMIT {int(limit)}"
        return total, self.conn.execute(sql, params).fetchall()

    def stats(self):
        c = self.conn
        return dict(
            total=self.count(),
            surnames=c.execute("SELECT LOWER(TRIM(surname)) s, COUNT(*) n FROM students "
                               "WHERE TRIM(surname)<>'' GROUP BY s ORDER BY n DESC LIMIT 8").fetchall(),
            by_std=c.execute("SELECT standard_in s, COUNT(*) n FROM students WHERE standard_in<>'' "
                             "GROUP BY s ORDER BY n DESC").fetchall(),
            places=c.execute("SELECT COUNT(DISTINCT LOWER(TRIM(birthplace))) FROM students").fetchone()[0],
            recent=c.execute("SELECT * FROM students ORDER BY id DESC LIMIT 8").fetchall(),
            years=[dict(y=r[0], n=r[1]) for r in c.execute(
                "SELECT substr(TRIM(doa), -4) y, COUNT(*) n FROM students WHERE TRIM(doa) LIKE '%/____' "
                "GROUP BY y ORDER BY y") if r[0].isdigit() and 1900 <= int(r[0]) <= _dt.date.today().year + 1],
        )


def read_table_file(name, data):
    """Read .csv / .xls / .xlsx bytes into a list of dicts keyed by the XLS headers."""
    ext = os.path.splitext(name)[1].lower()
    if ext == ".csv":
        rows = list(csv.reader(io.StringIO(data.decode("utf-8-sig", errors="replace"))))
    elif ext == ".xls":
        import xlrd
        sh = xlrd.open_workbook(file_contents=data).sheet_by_index(0)
        rows = [sh.row_values(r) for r in range(sh.nrows)]
    elif ext == ".xlsx":
        import openpyxl
        sh = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True).active
        rows = [list(r) for r in sh.iter_rows(values_only=True)]
    else:
        raise ValueError("Please choose a .xls, .xlsx or .csv file")
    if not rows:
        return []
    header = [clean(h).lower().replace(" ", "_") for h in rows[0]]
    out = []
    for r in rows[1:]:
        rec = {header[i]: clean(v) for i, v in enumerate(r) if i < len(header)}
        if any(rec.get(k) for k in FIELD_KEYS):
            out.append(rec)
    return out


# ================================================================ templates
TEMPLATES = {
"search.html": """{% extends "layout.html" %}{% block main %}
<h1>Search GR Number</h1>
<form class="card row" id="f">
 <input name="q" id="q" value="{{ q }}" placeholder="Type a name, surname or GR number…" style="flex:1;min-width:220px" autofocus autocomplete="off">
 <select name="mode" id="mode">{% for m in modes %}<option {{ 'selected' if m==mode }}>{{ m }}</option>{% endfor %}</select>
 <select name="std" id="std"><option value="">Any Std</option>{% for x in standards %}<option {{ 'selected' if x==std }}>{{ x }}</option>{% endfor %}</select>
 <button class="btn">Search</button>
 {% if can('admin') %}<a class="btn ghost" id="exp" href="{{ url_for('export_csv', q=q, mode=mode, std=std) }}">Export CSV</a>{% endif %}
</form>
<p class="muted" style="margin:-6px 0 12px;font-size:13px">🤖 Tip: you can type sentences like <i>std 8 admitted 1993 from visnagar patel</i> or <i>born 1980 barot</i>. Small spelling mistakes are corrected.</p>
<div class="card"><p class="muted" id="count" style="margin-top:0"></p><div id="ai" style="margin:-6px 0 10px"></div>
<div class="scroll wide"><table><thead><tr>{% for k,l in fields %}<th>{{ l }}</th>{% endfor %}<th></th></tr></thead><tbody id="rows"></tbody></table></div>
<div class="cards" id="cards"></div></div>
<script>
const F = {{ field_keys|tojson }}, EDIT = "{{ url_for('edit', sid=0) }}".replace(/0$/, ""), CAN_EDIT = {{ can('admin')|tojson }};
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
function hl(v, words){ let s = esc(v); for (const w of words) if (w) s = s.replace(new RegExp("(" + w.replace(/[.*+?^${}()|[\\]\\\\]/g,"\\\\$&") + ")","ig"), "<mark>$1</mark>"); return s; }
let timer, seq = 0;
async function run(){
  const p = new URLSearchParams(new FormData(document.getElementById("f"))), my = ++seq;
  history.replaceState(null, "", "?" + p); const ex = document.getElementById("exp"); if (ex) ex.href = "{{ url_for('export_csv') }}?" + p;
  const d = await (await fetch("{{ url_for('api_search') }}?" + p)).json(); if (my !== seq) return;
  const words = esc(p.get("q")).toLowerCase().split(/\\s+/);
  document.getElementById("count").textContent = d.total.toLocaleString() + " student" + (d.total==1?"":"s") + " found" + (d.total > d.rows.length ? " — showing first " + d.rows.length + ", refine your search" : "");
  document.getElementById("ai").innerHTML = (d.understood && d.understood.length ? "🤖 Understood: " + d.understood.map(c => "<span class='badge admin' style='margin:2px'>" + esc(c) + "</span>").join("") : "")
    + (d.suggest ? " 🤖 Did you mean <a href='#' id='sug'><b>" + esc(d.suggest) + "</b></a>?" : "");
  const sg = document.getElementById("sug"); if (sg) sg.onclick = e => { e.preventDefault(); document.getElementById("q").value = d.suggest; run(); };
  document.getElementById("rows").innerHTML = d.rows.map(r => "<tr ondblclick=\\"location='" + EDIT + r.id + "'\\">" +
     F.map(k => "<td" + (k=="grno"?" class=gr":"") + ">" + hl(r[k], ["grno","surname","firstname","lastname","birthplace"].includes(k) ? words : []) + "</td>").join("") +
     "<td>" + acts(r) + "</td></tr>").join("");
  const T = s => esc(s).replace(/\\b\\w/g, c => c.toUpperCase());
  document.getElementById("cards").innerHTML = d.rows.map(r => "<div class='scard'>" +
     "<div class='t'><span class='nm'>" + hl(T(r.firstname) + " " + T(r.surname), words) + "</span><span class='gr'>GR " + hl(r.grno, words) + "</span></div>" +
     "<div class='d'>Father: " + hl(T(r.lastname), words) + (r.birthplace ? " · " + hl(T(r.birthplace), words) : "") +
     "<br>DOB " + esc(r.dob || "—") + " · Std " + esc(r.standard_in || "—") + " → " + esc(r.standard_out || "—") +
     "<br>Admitted " + esc(r.doa || "—") + (r.dol ? " · Left " + esc(r.dol) : "") + "</div>" +
     "<div class='acts'>" + acts(r) + "</div></div>").join("");
}
function acts(r){ return "<button type='button' class='btn sm ghost' onclick=\\"copyGR(this,'" + esc(r.grno) + "')\\">Copy GR</button> <a class='btn sm' href='" + EDIT + r.id + "'>" + (CAN_EDIT ? "Edit" : "View") + "</a>"; }
function copyGR(b, v){   // clipboard API needs https; fall back for phones on http://192.168.x.x
  const done = () => b.textContent = "Copied ✓";
  if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(v).then(done);
  const t = document.createElement("textarea"); t.value = v; document.body.appendChild(t); t.select();
  try { document.execCommand("copy"); done(); } catch (e) { prompt("GR number:", v); } t.remove();
}
document.getElementById("f").onsubmit = e => { e.preventDefault(); run(); };
document.getElementById("q").oninput = () => { clearTimeout(timer); timer = setTimeout(run, 200); };
document.getElementById("mode").onchange = document.getElementById("std").onchange = run;
run();
</script>{% endblock %}""",

"add.html": """{% extends "layout.html" %}{% block main %}
<h1>Add Entries</h1>
<form method="post" class="card" id="addf">
 <input type="hidden" name="csrf" value="{{ csrf }}">
 <p class="muted" style="margin-top:0">Fill one row per student. Use <b>+ Add row</b> (or press Enter in the last row) to add as many as you need, then <b>Save all</b>.
 Fields marked <b>*</b> are required — every entry is checked and must be complete and correct before it's saved. Empty rows are skipped.</p>
 <div class="scroll"><table class="entry"><thead><tr>{% for k,l in fields %}<th>{{ l }}{% if k in required %} *{% endif %}</th>{% endfor %}<th></th></tr></thead>
 <tbody id="body"></tbody></table></div>
 <div class="row" style="margin-top:14px">
  <button type="button" class="btn ghost" onclick="addRow(true)">+ Add row</button>
  <button type="button" class="btn ghost" onclick="for(let i=0;i<5;i++)addRow()">+ 5 rows</button>
  <div style="flex:1"></div><button class="btn">💾 Save all</button></div>
</form>
<datalist id="stds">{% for x in standards %}<option>{{ x }}</option>{% endfor %}</datalist>
<script>
const F = {{ field_keys|tojson }}, body = document.getElementById("body");
const LBL = {{ dict(fields)|tojson }};
const PREV = {{ prev|tojson }}, REQ = {{ required|tojson }}, DATES = {{ date_fields|tojson }};
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
function addRow(copy, item){
  const last = body.lastElementChild, tr = document.createElement("tr"), vals = item && item.vals, errs = (item && item.errs) || {};
  tr.innerHTML = F.map(k => `<td data-label="${LBL[k]}${REQ.includes(k)?" *":""}"><input name="${k}[]" ${DATES.includes(k)?'type="date"':""} ${k.startsWith("standard")?'list="stds" style="width:70px"':""} ${k=="grno"?'style="width:90px" inputmode="numeric"':""} ${errs[k]?'class="err"':""}>${errs[k]?'<div class="em">'+esc(errs[k])+'</div>':""}</td>`).join("") +
    `<td class="x"><button type="button" class="btn sm ghost" onclick="this.closest('tr').remove()">✕ Remove</button></td>`;
  body.appendChild(tr);
  if (vals) F.forEach((k,i) => tr.querySelectorAll("input")[i].value = vals[k] || "");
  else if (copy && last) for (const k of ["religion","doa","standard_in","dol","standard_out"]) {   // same batch -> copy shared values
    const i = F.indexOf(k); tr.querySelectorAll("input")[i].value = last.querySelectorAll("input")[i].value; }
  tr.querySelector("input").focus();
}
// 🤖 live AI hints: spelling suggestions, unusual age / GR, possible duplicate person
const timers = new WeakMap();
body.addEventListener("change", e => {
  const tr = e.target.closest("tr"); if (!tr) return;
  clearTimeout(timers.get(tr)); timers.set(tr, setTimeout(() => aiHints(tr), 400));
});
async function aiHints(tr){
  const inputs = tr.querySelectorAll("input"), vals = {};
  F.forEach((k, i) => vals[k] = inputs[i].value);
  if (!vals.firstname && !vals.surname && !vals.grno) return;
  let d; try { d = await (await fetch("{{ url_for('api_ai_hints') }}", {method: "POST", headers: {"Content-Type": "application/json", "X-CSRF": {{ csrf|tojson }}}, body: JSON.stringify({vals})})).json(); } catch (e) { return; }
  tr.querySelectorAll(".aihint").forEach(h => h.remove());
  d.hints.forEach(h => {
    const i = F.indexOf(h.field), td = inputs[i].closest("td"), div = document.createElement("div");
    div.className = "aihint";
    div.innerHTML = "🤖 " + esc(h.msg) + (h.value ? " <button type='button'>Use</button>" : "") + (h.link ? " <a href='" + h.link + "' target='_blank'>open</a>" : "");
    if (h.value) div.querySelector("button").onclick = () => { inputs[i].value = h.value; div.remove(); };
    td.appendChild(div);
  });
}
body.addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); if (e.target.closest("tr") === body.lastElementChild) addRow(true); else e.target.closest("tr").nextElementSibling.querySelector("input").focus(); }});
if (PREV.length) PREV.forEach(p => addRow(false, p));
else { addRow(); if (innerWidth > 760) { addRow(true); addRow(true); } }
body.querySelector("input").focus();
</script>{% endblock %}""",

"edit.html": """{% extends "layout.html" %}{% block main %}
{% set ro = not can('admin') %}
<h1>GR No. <span class="gr">{{ r.grno or '—' }}</span> · {{ (r.firstname or '')|title }} {{ (r.surname or '')|title }}</h1>
{% if errs %}<div class="flash error">⚠ This record is incomplete or has mistakes ({{ errs|length }}) — shown in red below.{% if not ro %} It can only be saved once everything is correct.{% endif %}</div>{% endif %}
<form method="post" class="card"><input type="hidden" name="csrf" value="{{ csrf }}">
 <div class="form">{% for k,l in fields %}<label>{{ l }}{{ ' *' if k in required and not ro }}
  <input name="{{ k }}" value="{{ vals[k] }}" type="{{ types.get(k, 'text') if not ro else 'text' }}" class="{{ 'err' if k in errs }}" {{ 'readonly' if ro }} {{ 'list=stds' if k.startswith('standard') }} {% if types.get(k) == 'text' and k in date_fields %}placeholder="DD/MM/YYYY"{% endif %}>
  {% if k in errs %}<span class="em" style="max-width:none">{{ errs[k] }}</span>{% endif %}</label>{% endfor %}</div>
 <div class="row" style="margin-top:18px">{% if not ro %}<button class="btn">Save changes</button>{% endif %}<a class="btn ghost" href="javascript:history.back()">Back</a>
 <a class="btn ghost" href="{{ url_for('print_record', sid=r.id) }}">🖨 Print</a><div style="flex:1"></div>
 {% if not ro %}<button class="btn red" formaction="{{ url_for('delete', sid=r.id) }}" onclick="return confirm('Delete this student permanently?')">Delete</button>{% endif %}</div>
</form><datalist id="stds">{% for x in standards %}<option>{{ x }}</option>{% endfor %}</datalist>
{% if not ro %}<script>
// 🤖 live AI hints while editing
(function(){
  const F = {{ field_keys|tojson }}, form = document.querySelector("form.card");
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  let t;
  async function hints(){
    const vals = {}; F.forEach(k => vals[k] = form.elements[k].value);
    let d; try { d = await (await fetch("{{ url_for('api_ai_hints') }}", {method: "POST", headers: {"Content-Type": "application/json", "X-CSRF": {{ csrf|tojson }}}, body: JSON.stringify({vals, id: {{ r.id }}})})).json(); } catch (e) { return; }
    form.querySelectorAll(".aihint").forEach(h => h.remove());
    d.hints.forEach(h => {
      const inp = form.elements[h.field], div = document.createElement("span");
      div.className = "aihint"; div.style.maxWidth = "none";
      div.innerHTML = "🤖 " + esc(h.msg) + (h.value ? " <button type='button'>Use</button>" : "") + (h.link ? " <a href='" + h.link + "'>open</a>" : "");
      if (h.value) div.querySelector("button").onclick = () => { inp.value = h.value; div.remove(); };
      inp.closest("label").appendChild(div);
    });
  }
  form.addEventListener("change", () => { clearTimeout(t); t = setTimeout(hints, 400); });
  hints();
})();
</script>{% endif %}{% endblock %}""",

"import.html": """{% extends "layout.html" %}{% block main %}
<h1>Smart Import</h1>
<form method="post" enctype="multipart/form-data" class="card"><input type="hidden" name="csrf" value="{{ csrf }}">
 <h3>Upload any Excel or CSV file with student data</h3>
 <p class="muted" style="margin-top:0">The system reads it and sets everything up automatically:</p>
 <ul class="muted" style="margin-top:0;line-height:1.7">
  <li>Finds the heading row and works out which column is GR No., name, father, dates, standard… (any heading names, any column order)</li>
  <li>Splits full names like <i>Patel Vivek Chandrakant</i> into surname / first name / father</li>
  <li>Reads any date style (15/06/2019, 2019-06-15, 15-Jun-19, Excel dates) and standards like 8, 8th, Std 8 → VIII</li>
  <li><b>Only perfect, complete rows are saved.</b> Rows with missing or wrong data are shown for you to fix first</li>
 </ul>
 <div class="row"><input type="file" name="file" accept=".xls,.xlsx,.xlsm,.csv,.txt" required><button class="btn">Upload & check</button></div>
 <p class="muted" style="font-size:13px;margin-bottom:0">Nothing is saved until you press Import on the next screen. A backup is made before every import.</p>
</form>
{% if jobs %}<div class="card"><h3>Unfinished imports</h3>
 {% for tok, j in jobs %}<p><a href="{{ url_for('import_review', tok=tok) }}"><b>{{ j.filename }}</b></a> <span class="muted">— uploaded by {{ j.user }} at {{ j.created_txt }}</span></p>{% endfor %}</div>{% endif %}
<div class="card"><h3>Backup / export</h3>
 <p class="muted">Download all {{ '{:,}'.format(total) }} students as a CSV file (opens in Excel).</p>
 <a class="btn" href="{{ url_for('export_csv') }}">⬇ Export all to CSV</a></div>{% endblock %}""",

"review.html": """{% extends "layout.html" %}{% block main %}
<h1>Check import <span class="muted" style="font-weight:500">— {{ job.filename }}</span></h1>
<div class="grid g4">
 <div class="card stat"><b class="ok">✓ {{ n.ready }}</b><span>Perfect — ready to import</span></div>
 <div class="card stat"><b class="warn">⚠ {{ n.fix }}</b><span>Need fixing</span></div>
 <div class="card stat"><b>⧉ {{ n.dup }}</b><span>GR No. already in system</span></div>
 <div class="card stat"><b class="muted">{{ n.done }}</b><span>Imported{% if n.skipped %} · {{ n.skipped }} skipped{% endif %}{% if n.empty %} · {{ n.empty }} empty rows ignored{% endif %}</span></div>
</div>
<form method="post" action="{{ url_for('import_commit', tok=tok) }}" class="card row"><input type="hidden" name="csrf" value="{{ csrf }}">
 {% set n_go = n.ready + (n.dup if job.dup == 'update' else 0) %}
 <button class="btn" {{ 'disabled style=opacity:.5' if not n_go }}>✓ Import {{ n.ready }} perfect row{{ '' if n.ready == 1 else 's' }}{% if job.dup == 'update' and n.dup %} + update {{ n.dup }} existing{% endif %}</button>
 {% if n.fix %}<a class="btn ghost" href="{{ url_for('import_problems_csv', tok=tok) }}">⬇ Download rows to fix in Excel</a>{% endif %}
 <div style="flex:1"></div><button class="btn ghost" formaction="{{ url_for('import_cancel', tok=tok) }}" onclick="return confirm('Close this import? Rows not imported yet will be dropped.')">Close import</button>
</form>
<details class="card" {{ 'open' if show_map }}><summary><b>🔎 How your file was read</b> <span class="muted">— sheet "{{ job.sheet }}", {{ 'heading in row ' ~ (job.header + 1) if job.header >= 0 else 'no heading row' }}, {{ cols|selectattr('field', 'ne', 'ignore')|list|length }} of {{ cols|length }} columns used. Click to check or change.</span></summary>
<form method="post" action="{{ url_for('import_map', tok=tok) }}"><input type="hidden" name="csrf" value="{{ csrf }}">
 <div class="form" style="margin:14px 0">
  <label>Heading row<select name="header"><option value="-1">No heading row</option>{% for r in range(25) %}<option value="{{ r }}" {{ 'selected' if r == job.header }}>Row {{ r + 1 }}</option>{% endfor %}</select></label>
  <label>Full names are written<select name="name_order"><option value="sff" {{ 'selected' if job.name_order == 'sff' }}>Surname First Father (Patel Vivek Chandrakant)</option><option value="ffs" {{ 'selected' if job.name_order == 'ffs' }}>First Father Surname (Vivek Chandrakant Patel)</option></select></label>
  <label>Dates are written<select name="date_fmt"><option value="auto" {{ 'selected' if job.date_fmt == 'auto' }}>Auto-detect ({{ detected_order }})</option><option value="dmy" {{ 'selected' if job.date_fmt == 'dmy' }}>Day/Month/Year (15/06/2019)</option><option value="mdy" {{ 'selected' if job.date_fmt == 'mdy' }}>Month/Day/Year (6/15/2019)</option></select></label>
  <label>If the GR No. is already in the system<select name="dup"><option value="skip" {{ 'selected' if job.dup == 'skip' }}>Skip it (keep the existing record)</option><option value="update" {{ 'selected' if job.dup == 'update' }}>Replace the existing record</option></select></label>
 </div>
 <div class="scroll"><table><thead><tr><th>Column in your file</th><th>Example values</th><th>Goes into</th></tr></thead><tbody>
 {% for c in cols %}<tr><td><b>{{ c.title }}</b></td><td class="muted" style="white-space:normal;min-width:200px">{{ c.samples|join('  ·  ') }}</td>
  <td><select name="col{{ c.idx }}">{% for k, l in choices %}<option value="{{ k }}" {{ 'selected' if k == c.field }}>{{ l }}</option>{% endfor %}</select></td></tr>{% endfor %}
 </tbody></table></div>
 <p class="muted">Needed for a perfect entry: GR No., Surname, First Name, Father Name, Date of Birth, Date of Admission, Std. In{% if missing %} — <b class="warn">not found in your file: {{ missing|join(', ') }}</b>{% endif %}</p>
 <button class="btn">↻ Apply & re-check</button>
</form></details>

{% if fix %}<form method="post" action="{{ url_for('import_fix', tok=tok) }}" class="card"><input type="hidden" name="csrf" value="{{ csrf }}">
 <h3>⚠ Rows that need fixing ({{ n.fix }})</h3>
 <p class="muted" style="margin-top:0">Correct the red boxes and press <b>Save fixes & re-check</b>. Dates as DD/MM/YYYY. Tick <b>Skip</b> for rows you don't want to import.</p>
 <div class="scroll"><table class="entry fixt"><thead><tr><th>Excel row</th>{% for k, l in fields %}<th>{{ l }}{{ ' *' if k in required }}</th>{% endfor %}<th>Skip</th></tr></thead><tbody>
 {% for r in fix %}<tr><td data-label="Excel row"><b>{{ r.excel_row }}</b><input type="hidden" name="rows" value="{{ r.i }}"></td>
  {% for k, l in fields %}<td data-label="{{ l }}{{ ' *' if k in required }}"><input name="f{{ r.i }}_{{ k }}" value="{{ r.show[k] }}" class="{{ 'err' if k in r.errs }}" {% if k in date_fields %}placeholder="DD/MM/YYYY" inputmode="numeric"{% endif %}>{% if k in r.errs %}<div class="em">{{ r.errs[k] }}</div>{% endif %}</td>{% endfor %}
  <td data-label="Skip this row"><input type="checkbox" name="skip{{ r.i }}" style="min-width:0"></td></tr>{% endfor %}
 </tbody></table></div>
 {% if n.fix > fix|length %}<p class="muted">Showing the first {{ fix|length }} of {{ n.fix }}. Save these and the next ones appear.</p>{% endif %}
 <div style="margin-top:12px"><button class="btn">💾 Save fixes & re-check</button></div>
</form>{% endif %}

{% if dups %}<div class="card"><h3>⧉ GR No. already in the system ({{ n.dup }})</h3>
 <p class="muted" style="margin-top:0">{{ 'These will replace the existing records when you import.' if job.dup == 'update' else 'These are skipped. To replace the existing records instead, change "If the GR No. is already in the system" above.' }}</p>
 <div class="scroll" style="max-height:300px"><table><thead><tr><th>Excel row</th><th>GR No.</th><th>In your file</th><th>Already in system</th></tr></thead><tbody>
 {% for r in dups[:200] %}<tr><td>{{ r.excel_row }}</td><td class="gr">{{ r.rec.grno }}</td><td>{{ r.rec.firstname }} {{ r.rec.surname }}</td><td><a href="{{ url_for('edit', sid=r.dup.id) }}">{{ (r.dup.firstname or '')|title }} {{ (r.dup.surname or '')|title }}</a></td></tr>{% endfor %}
 </tbody></table></div></div>{% endif %}

{% if ready %}<div class="card"><h3 class="ok">✓ Perfect rows ready to import ({{ n.ready }})</h3>
 <div class="scroll" style="max-height:400px"><table><thead><tr><th>Row</th>{% for k, l in fields %}<th>{{ l }}</th>{% endfor %}</tr></thead><tbody>
 {% for r in ready[:100] %}<tr><td>{{ r.excel_row }}</td>{% for k, l in fields %}<td class="{{ 'gr' if k == 'grno' }}">{{ r.rec[k] }}</td>{% endfor %}</tr>{% endfor %}
 </tbody></table></div>{% if n.ready > 100 %}<p class="muted">Showing the first 100.</p>{% endif %}</div>{% endif %}
{% endblock %}""",

"health.html": """{% extends "layout.html" %}{% block main %}
<h1>Data Health</h1>
<div class="card"><b style="font-size:18px">{{ '{:,}'.format(perfect) }} of {{ '{:,}'.format(total) }} records are perfect ({{ pct }}%)</b>
 <div class="bar" style="height:12px;margin-top:10px"><i style="width:{{ pct }}%;background:var(--ok)"></i></div>
 <p class="muted" style="margin-bottom:0">A perfect record has GR No., surname, first name, father name, date of birth, date of admission and standard — with real dates in a sensible order and a GR No. used only once.</p></div>
<div class="card"><a class="chip {{ 'on' if not show }}" href="{{ url_for('health') }}">All problems ({{ '{:,}'.format(bad) }})</a>
 {% for k, c in counts %}<a class="chip {{ 'on' if show == k }}" href="{{ url_for('health', show=k) }}">{{ labels.get(k, k) }} ({{ '{:,}'.format(c) }})</a>{% endfor %}</div>
<div class="card">{% if not rows %}<p class="ok" style="margin:0">✓ Nothing to fix here.</p>{% else %}
 <div class="scroll wide"><table><thead><tr><th>GR No.</th><th>Name</th><th>Problems</th><th></th></tr></thead><tbody>
 {% for r in rows %}<tr><td class="gr">{{ r.grno or '—' }}</td><td>{{ (r.firstname or '')|title }} {{ (r.surname or '')|title }}</td>
  <td style="white-space:normal">{% for k, e in r.errs.items() %}<span class="badge off" style="margin:1px">{{ labels.get(k, k) }}: {{ e }}</span> {% endfor %}</td>
  <td>{% if can('admin') %}<a class="btn sm" href="{{ url_for('edit', sid=r.id) }}">Fix</a>{% endif %}</td></tr>{% endfor %}
 </tbody></table></div>
 <div class="cards">{% for r in rows %}<div class="scard"><div class="t"><span class="nm">{{ (r.firstname or '')|title }} {{ (r.surname or '')|title }}</span><span class="gr">GR {{ r.grno or '—' }}</span></div>
  <div class="d">{% for k, e in r.errs.items() %}{{ labels.get(k, k) }}: {{ e }}<br>{% endfor %}</div><div class="acts"><a class="btn sm" href="{{ url_for('edit', sid=r.id) }}">Fix</a></div></div>{% endfor %}</div>
 {% if shown < matching %}<p class="muted">Showing {{ shown }} of {{ '{:,}'.format(matching) }}. Fix these and more appear.</p>{% endif %}{% endif %}</div>
{% endblock %}""",

"print.html": """{% extends "base.html" %}{% block force %}light{% endblock %}{% block title %}GR {{ r.grno }} – {{ r.firstname|title }} {{ r.surname|title }}{% endblock %}{% block body %}
<style>body{background:#fff}@media print{.noprint{display:none}@page{margin:18mm}}
.sheet{max-width:760px;margin:24px auto;padding:28px;border:1px solid var(--line);border-radius:12px}
.sheet table td{white-space:normal;padding:10px;font-size:15px}.sheet table td:first-child{color:var(--m);width:38%}
.sign{display:flex;justify-content:space-between;margin-top:70px}.sign div{border-top:1px solid #000;padding-top:6px;width:200px;text-align:center}</style>
<div class="noprint row" style="max-width:760px;margin:16px auto 0;padding:0 12px"><button class="btn" onclick="print()">🖨 Print</button><a class="btn ghost" href="javascript:history.back()">Back</a></div>
<div class="sheet">
 <div class="row" style="border-bottom:2px solid var(--p);padding-bottom:14px;margin-bottom:16px">{% if S.logo %}{% with cls='' %}{% include 'logo.html' %}{% endwith %}{% endif %}
  <div><b style="font-size:22px;color:var(--p)">{{ S.school_name }}</b><br><span class="muted">Student Record — General Register</span></div>
  <div style="flex:1"></div><div style="text-align:right"><span class="muted">GR No.</span><br><b class="gr" style="font-size:26px">{{ r.grno }}</b></div></div>
 <table>{% for k, l in fields %}{% if k != 'grno' %}<tr><td>{{ l }}</td><td><b>{{ (r[k] or '—')|title if k in ('surname','firstname','lastname','religion','subcast','birthplace') else (r[k] or '—') }}</b></td></tr>{% endif %}{% endfor %}</table>
 <div class="sign"><div>Clerk</div><div>Principal</div></div>
 <p class="muted" style="font-size:12px;margin-top:30px">Printed {{ now }} by {{ me.username }}</p>
</div>{% endblock %}""",

"users.html": """{% extends "layout.html" %}{% block main %}
<h1>Users & Access</h1>
<div class="card"><h3>Access levels</h3>
 {% for k, v in roles.items() %}<p style="margin:6px 0"><span class="badge {{ k }}">{{ v }}</span> <span class="muted">{{ role_help[k] }}</span></p>{% endfor %}</div>
<form method="post" action="{{ url_for('user_add') }}" class="card"><input type="hidden" name="csrf" value="{{ csrf }}">
 <h3>Add a user</h3>
 <div class="form">
  <label>Username<input name="username" required pattern="[A-Za-z0-9._-]{3,30}" title="3–30 letters, numbers, . _ -" autocapitalize="none"></label>
  <label>Password (min 6)<input name="password" type="password" minlength="6" required autocomplete="new-password"></label>
  <label>Access level<select name="role">{% for k, v in roles.items() %}<option value="{{ k }}" {{ 'selected' if k=='local' }}>{{ v }}</option>{% endfor %}</select></label>
  <label>&nbsp;<button class="btn">+ Add user</button></label>
 </div></form>
<div class="card"><h3>All users ({{ users|length }})</h3>
{% for u in users %}<div class="ucard">
 <div class="row" style="justify-content:space-between;margin-bottom:10px">
  <div><b style="font-size:17px">{{ u.username }}</b> <span class="badge {{ u.role }}">{{ roles[u.role] }}</span>{% if not u.active %} <span class="badge off">Disabled</span>{% endif %}{% if u.username == me.username %} <span class="muted">(you)</span>{% endif %}</div>
  <span class="muted" style="font-size:13px">Last login: {{ u.last_login or 'never' }}</span></div>
 {% if u.username != me.username %}
 <form method="post" action="{{ url_for('user_update', name=u.username) }}" class="row" style="margin-bottom:8px"><input type="hidden" name="csrf" value="{{ csrf }}">
  <select name="role">{% for k, v in roles.items() %}<option value="{{ k }}" {{ 'selected' if k==u.role }}>{{ v }}</option>{% endfor %}</select>
  <select name="active"><option value="1" {{ 'selected' if u.active }}>Active</option><option value="0" {{ 'selected' if not u.active }}>Disabled</option></select>
  <button class="btn sm">Save access</button></form>{% endif %}
 <form method="post" action="{{ url_for('user_email', name=u.username) }}" class="row" style="margin-bottom:8px"><input type="hidden" name="csrf" value="{{ csrf }}">
  <input name="email" type="email" value="{{ u.email or '' }}" placeholder="📧 Email for alerts" style="flex:1;min-width:180px" autocapitalize="none">
  <select name="email_level">{% for v, l in email_levels %}<option value="{{ v }}" {{ 'selected' if (u.email_level or 'warning') == v }}>{{ l }}</option>{% endfor %}</select>
  <button class="btn sm ghost">Save email</button></form>
 <form method="post" action="{{ url_for('user_password', name=u.username) }}" class="row"><input type="hidden" name="csrf" value="{{ csrf }}">
  <input name="password" type="password" minlength="6" required placeholder="New password for {{ u.username }}" autocomplete="new-password" style="flex:1;min-width:180px">
  <button class="btn sm">Set password</button>
  {% if u.username != me.username %}<button class="btn sm red" formaction="{{ url_for('user_delete', name=u.username) }}" formnovalidate onclick="return confirm('Delete user {{ u.username }}?')">Delete user</button>{% endif %}
 </form></div>{% endfor %}
</div>{% endblock %}""",

"insights.html": """{% extends "layout.html" %}{% block main %}
<h1>AI Insights</h1>
<p class="muted" style="margin-top:-8px">The AI learns from your own {{ '{:,}'.format(m.n) }} student records and the activity log — on this laptop, nothing is sent to the internet. It re-learns automatically when the data changes.</p>
<div class="card row">
 {% for t, l in [('spelling','🧹 Spelling clean-up'),('unusual','📈 Unusual records'),('dupes','🧍 Possible duplicate people'),('learned','🧠 What the AI learned')] + ([('users','👤 User behaviour')] if can('master') else []) %}
 <a class="chip {{ 'on' if tab == t }}" href="{{ url_for('insights', tab=t) }}">{{ l }}</a>{% endfor %}</div>

{% if tab == 'spelling' %}
<div class="card"><h3>🧹 Same word, different spellings</h3>
 <p class="muted" style="margin-top:0">The AI groups spellings that look like the same word with a typo (e.g. <i>visngar</i>, <i>visanagar</i> → <b>Visnagar</b>). <b>Untick anything that is really a different place / word</b>, correct the spelling in the box if needed, then press Merge. A backup is made first.</p>
 <div class="row" style="margin-bottom:10px">{% for f in spell_fields %}<a class="chip {{ 'on' if field == f }}" href="{{ url_for('insights', tab='spelling', field=f) }}">{{ labels[f] }}</a>{% endfor %}</div>
 {% for c in clusters %}<form method="post" action="{{ url_for('insights_merge') }}" class="ucard"><input type="hidden" name="csrf" value="{{ csrf }}"><input type="hidden" name="field" value="{{ field }}">
  {% for r in c.canon_raws %}<input type="hidden" name="raw" value="{{ r }}">{% endfor %}
  <div><b style="font-size:16px">{{ c.canon }}</b> <span class="muted">— used {{ '{:,}'.format(c.canon_n) }} times. Probably the same:</span></div>
  <div class="row" style="margin-top:6px">{% for raw, n in c.variant_raws %}<label class="check" style="background:var(--badbg);border-radius:10px;padding:5px 10px;font-size:14px !important"><input type="checkbox" name="raw" value="{{ raw }}" checked> {{ raw }} <span class="muted">({{ n }})</span></label>{% endfor %}</div>
  {% if can('admin') %}<div class="row" style="margin-top:8px"><input name="canon" value="{{ c.canon }}" style="max-width:240px">
   <button class="btn sm" onclick="return confirm('Change the ticked spellings to this one (and tidy capital letters of the {{ c.canon_n }} existing ones)?')">Merge ticked into this spelling</button></div>{% endif %}</form>
 {% else %}<p class="ok">✓ No spelling problems found for {{ labels[field] }}.</p>{% endfor %}</div>

{% elif tab == 'unusual' %}
<div class="card"><h3>📈 Records that look unusual ({{ '{:,}'.format(anom_total) }})</h3>
 <p class="muted" style="margin-top:0">Compared with the rest of the register: admission age far from normal for that standard, or a GR number that doesn't match its admission year. Often a typing mistake in a date.</p>
 <div class="scroll wide"><table><thead><tr><th>GR No.</th><th>Name</th><th>What looks wrong</th><th></th></tr></thead><tbody>
 {% for a in anoms %}<tr><td class="gr">{{ a.r.grno }}</td><td>{{ (a.r.firstname or '')|title }} {{ (a.r.surname or '')|title }}</td><td style="white-space:normal"><span class="badge admin">{{ a.kind }}</span> {{ a.msg }}</td><td><a class="btn sm" href="{{ url_for('edit', sid=a.r.id) }}">Check</a></td></tr>
 {% else %}<tr><td colspan="4" class="ok">✓ Nothing unusual found.</td></tr>{% endfor %}</tbody></table></div>
 <div class="cards">{% for a in anoms %}<div class="scard"><div class="t"><span class="nm">{{ (a.r.firstname or '')|title }} {{ (a.r.surname or '')|title }}</span><span class="gr">GR {{ a.r.grno }}</span></div><div class="d">{{ a.msg }}</div><div class="acts"><a class="btn sm" href="{{ url_for('edit', sid=a.r.id) }}">Check</a></div></div>{% endfor %}</div></div>

{% elif tab == 'dupes' %}
<div class="card"><h3>🧍 Same student entered twice? ({{ '{:,}'.format(dupe_total) }})</h3>
 <p class="muted" style="margin-top:0">Different GR numbers but the same name and the same birth date or father's name.</p>
 {% for d in dupes %}<div class="ucard"><span class="badge admin">{{ d.why }}</span>
  <div class="grid g2" style="margin-top:8px">{% for r in (d.a, d.b) %}<div><a href="{{ url_for('edit', sid=r.id) }}"><b class="gr">GR {{ r.grno }}</b></a> {{ (r.firstname or '')|title }} {{ (r.lastname or '')|title }} {{ (r.surname or '')|title }}<br>
   <span class="muted" style="font-size:13px">Born {{ r.dob or '—' }} · Admitted {{ r.doa or '—' }} Std {{ r.standard_in or '—' }} · {{ (r.birthplace or '')|title }}</span></div>{% endfor %}</div></div>
 {% else %}<p class="ok">✓ No possible duplicates found.</p>{% endfor %}</div>

{% elif tab == 'learned' %}
<div class="grid g2"><div class="card"><h3>🎂 Normal admission age per standard</h3>
 <table><thead><tr><th>Std</th><th>Students</th><th>Typical age</th><th>Normal range</th></tr></thead><tbody>
 {% for s, a in m.age_table() %}<tr><td><b>{{ s }}</b></td><td>{{ '{:,}'.format(a.n) }}</td><td>{{ '%.1f'|format(a.median) }}</td><td>{{ '%.0f'|format(a.lo) }}–{{ '%.0f'|format(a.hi) }} years</td></tr>{% endfor %}</tbody></table>
 <p class="muted" style="font-size:13px">New entries far outside the normal range get flagged.</p></div>
 <div class="card"><h3>🔢 GR number → admission year</h3>
 <table><thead><tr><th>GR around</th><th>Usually admitted in</th></tr></thead><tbody>
 {% for gno, y in m.gr_guide() %}<tr><td class="gr">{{ '{:,}'.format(gno) }}</td><td>{{ y }}</td></tr>{% endfor %}</tbody></table>
 <p class="muted" style="font-size:13px">A GR number with an admission year far from its neighbours gets flagged.</p></div></div>
<div class="card"><h3>✍️ Spelling dictionary</h3><p class="muted" style="margin:0">Learned {{ '{:,}'.format(m.vocab.birthplace|length) }} birth places, {{ '{:,}'.format(m.vocab.subcast|length) }} sub-castes and {{ '{:,}'.format(m.vocab.religion|length) }} religions — used to suggest the right spelling while typing, and for the clean-up tab.</p></div>

{% elif tab == 'users' %}
<div class="card"><h3>👤 How each user normally works</h3>
 <p class="muted" style="margin-top:0">Learned from the activity log. Logins or changes far outside a user's usual pattern raise an alert (after about 15 logins the AI knows their normal hours; before that it uses school hours).</p>
 {% for p in profiles %}<div class="ucard"><div class="row" style="justify-content:space-between"><div><b>{{ p.u.username }}</b> <span class="badge {{ p.u.role }}">{{ roles[p.u.role] }}</span></div>
  <span class="muted" style="font-size:13px">{{ p.logins }} logins · {{ p.devices }} device/IP combination{{ '' if p.devices == 1 else 's' }} · about {{ '%.0f'|format(p.per_day) }} changes per active day</span></div>
  <div style="margin-top:8px"><div class="hbar">{% for h in p.hist %}<i title="{{ '%02d'|format(loop.index0) }}:00 — {{ h }} logins" style="height:{{ (100 * h / p.mx)|round }}%"></i>{% endfor %}</div>
  <div class="row muted" style="justify-content:space-between;font-size:11px"><span>00:00</span><span>06:00</span><span>12:00</span><span>18:00</span><span>23:00</span></div>
  <span class="muted" style="font-size:13px">Usual hours: {{ p.usual }}{% if not p.learned %} (still learning){% endif %}</span></div></div>{% endfor %}</div>
{% endif %}
{% endblock %}""",

"restarting.html": """{% extends "base.html" %}{% block body %}
<div style="min-height:100vh;display:grid;place-items:center;padding:16px"><div class="card" style="max-width:420px;text-align:center">
<h1>↻ Restarting…</h1><p>The app is restarting with the new settings.</p>
{% if new_url %}<p>Opening <b>{{ new_url }}</b> in a few seconds.</p>{% else %}<p class="muted">Other devices can no longer connect. Open it on this laptop at http://127.0.0.1:{{ port }}</p>{% endif %}
</div></div>
{% if new_url %}<script>setTimeout(function(){ location = {{ new_url|tojson }}; }, 4000);</script>{% endif %}{% endblock %}""",
}

NAV = [  # menu group, endpoint, icon, label, who can open it ("logs" = Settings → Logs access)
    ("Records", "dashboard", "home", "Dashboard", "local"),
    ("Records", "search", "search", "Search GR No.", "local"),
    ("Records", "add", "plus", "Add Entries", "admin"),
    ("Records", "import_page", "fileup", "Smart Import", "admin"),
    ("Records", "health", "pulse", "Data Health", "admin"),
    ("Intelligence", "insights", "sparkles", "AI Insights", "admin"),
    ("Intelligence", "monitor", "radar", "Live Monitor", "logs"),
    ("Intelligence", "logs", "list", "Activity Logs", "logs"),
    ("Intelligence", "notifications", "bell", "Alerts", "local"),
    ("Control", "users", "users", "Users & Access", "master"),
    ("Control", "services", "power", "Services", "master"),
    ("Control", "usb_page", "usb", "USB Backup", "master"),
    ("Control", "settings", "sliders", "Settings", "master"),
    ("Help", "about", "info", "About & Legal", "local"),
]


# ================================================================ web app
db = Database(DB_PATH)
if db.count() == 0 and os.path.exists(SEED_CSV):
    with open(SEED_CSV, "rb") as f:
        db.insert_many(read_table_file(SEED_CSV, f.read()))

app = Flask(__name__)
app.secret_key = db.secret()
TEMPLATES.update(ui.TEMPLATES)
TEMPLATES["legal.html"] = legal.LEGAL_TEMPLATE
TEMPLATES["base.html"] = TEMPLATES["base.html"].replace("</style>", legal.LEGAL_CSS + "</style>", 1)
app.jinja_loader = DictLoader(TEMPLATES)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024
app.permanent_session_lifetime = _dt.timedelta(days=30)     # "Keep me signed in"


def avatar_html(u, cls=""):
    """Profile photo, or coloured initials for people without one."""
    name = u if isinstance(u, str) else u["username"]
    vers = g.get("_avs")
    if vers is None:
        vers = g._avs = db.avatar_versions()
    if name in vers:
        return Markup(f'<img class="av {cls}" src="{url_for("avatar", name=name, v=vers[name])}" alt="">')
    return Markup(f'<span class="av {cls}" style="{ui.avatar_style(name)}">{mescape(name[:2].upper())}</span>')


def term_class(action):
    """Colour of an action in the console views (like `ls --color`)."""
    if action in BAD_ACTIONS or "failed" in action.lower():
        return "c-bad"
    if action == "Login":
        return "c-ok"
    if re.search(r"added|import|backup|restored", action, re.I):
        return "c-add"
    if re.search(r"edit|change|merge|password", action, re.I):
        return "c-ed"
    return "c-dim"


app.jinja_env.globals.update(ic=ui.ic, avatar=avatar_html, term_class=term_class)
app.jinja_env.filters["legalmd"] = lambda t: Markup(re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", str(mescape(t))))
ABOUT = dict(product=legal.PRODUCT, vendor=legal.VENDOR, copyright=legal.COPYRIGHT, build=legal.BUILD)


STARTED = time.time()
STATS = {"requests": 0}
ONLINE = {}          # (username, ip) -> details of their latest request
BLOCK_LOGGED = {}    # ip -> time we last logged a blocked attempt (avoid flooding the log)


def device_name(ua):
    ua = ua or ""
    dev = next((n for k, n in [("iPhone", "iPhone"), ("iPad", "iPad"), ("Android", "Android"),
                               ("Windows", "Windows PC"), ("Macintosh", "Mac"), ("Linux", "Linux")] if k in ua), "Device")
    br = next((n for k, n in [("Edg/", "Edge"), ("OPR/", "Opera"), ("SamsungBrowser", "Samsung"),
                              ("CriOS", "Chrome"), ("Chrome/", "Chrome"), ("Firefox/", "Firefox"),
                              ("Safari/", "Safari")] if k in ua), "")
    return f"{dev} · {br}" if br else dev


@app.before_request
def load_settings_and_check_ip():
    STATS["requests"] += 1
    g.S = db.settings()
    if g.S.get("wipe_state"):
        wipe_check()
    if not ip_allowed(request.remote_addr, parse_ip_rules(g.S["ip_allow"])[0]):
        ip = request.remote_addr
        if time.time() - BLOCK_LOGGED.get(ip, 0) > 600:
            BLOCK_LOGGED[ip] = time.time()
            dev = device_name(request.user_agent.string)
            record_event("-", "", ip, "Blocked device", f"Not in allowed IP list ({dev})", device=dev)
        return Response("This device is not allowed to open the GR-Number Finder. "
                        "Ask the Master user to add your IP address.", status=403)


@app.context_processor
def inject():
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    me = g.get("user")
    S = g.get("S") or db.settings()

    def can(role):
        if not me:
            return False
        if role == "logs":
            return LEVEL[me["role"]] >= LOGS_LEVEL.get(S.get("logs_access"), 3)
        return LEVEL[me["role"]] >= LEVEL[role]

    navs = []
    for group, ep, icon, label, who in NAV:
        if can(who):
            if not navs or navs[-1][0] != group:
                navs.append((group, []))
            navs[-1][1].append(dict(ep=ep, icon=icon, label=label))
    now = _dt.datetime.now()
    md = ui.md3_scheme(S["color"], S.get("md_variant") or "tonal")
    return dict(S=S, th=ui.theme_colors(S["color"]), p2=lighten(S["color"]),
                md_css=ui.md3_css(S["color"], S.get("md_variant") or "tonal"),
                md_surface={"light": md["light"]["surface"], "dark": md["dark"]["surface"]}, fields=FIELDS, field_keys=FIELD_KEYS,
                standards=STANDARDS, required=REQUIRED, date_fields=DATE_FIELDS,
                csrf=session["csrf"], me=me, roles=ROLES, role_help=ROLE_HELP, navs=navs, now=now,
                today_txt=f"{now:%A} {now.day} {now:%B} · {now:%H:%M}", about=ABOUT,
                unread=db.unread_count(me["username"], LEVEL[me["role"]]) if me else 0, can=can,
                wipe=wipe_view() if S.get("wipe_state") else None)


def logs_allowed(fn):
    """Logs & Live Monitor: who may open them is chosen in Settings → Logs access."""
    @wraps(fn)
    def wrapper(*a, **kw):
        if LEVEL[g.user["role"]] < LOGS_LEVEL.get(g.S.get("logs_access"), 3):
            flash("Your access level can't open the logs or live monitor. Ask the Master user.", "error")
            return redirect(url_for("dashboard"))
        return fn(*a, **kw)
    return wrapper


def need(role="local"):
    """Require login with at least this access level (local < admin < master)."""
    def deco(fn):
        @wraps(fn)
        def wrapper(*a, **kw):
            u = db.user(session.get("user", ""))
            # signed out if the user was deleted, disabled, or their password was changed elsewhere
            if (not u or not u["active"] or session.get("pv") != u["pwhash"][:16]
                    or session.get("at", 0) < FORCE_OUT.get(u["username"], 0)):
                session.clear()
                return redirect(url_for("login", next=request.path))
            g.user = u
            key = (u["username"], request.remote_addr)
            prev = ONLINE.get(key, {})
            ONLINE[key] = {"username": u["username"], "role": u["role"], "ip": request.remote_addr,
                           "device": device_name(request.user_agent.string), "seen": time.time(),
                           "since": prev.get("since", time.time()),
                           "page": prev.get("page", "") if request.path.startswith("/api/") else request.path}
            if request.method == "POST" and (request.form.get("csrf") or request.headers.get("X-CSRF")) != session.get("csrf"):
                abort(400)
            if (u["role"] == "master" and g.S.get("eula_version") != legal.EULA_VERSION
                    and request.endpoint not in ("eula_accept", "logout", "api_notifications", "avatar")):
                return redirect(url_for("legal", doc="eula", accept=1))
            if LEVEL.get(u["role"], 0) < LEVEL[role]:
                audit("Access denied", f"Tried to open {request.path}")
                flash("Your account doesn't have access to that page.", "error")
                return redirect(url_for("dashboard"))
            return fn(*a, **kw)
        return wrapper
    return deco


def audit(action, detail="", ref=None, meta=None):
    """Write one line to the Master's activity log (and let the AI watcher look at it)."""
    u = g.get("user")
    record_event(u["username"] if u else "-", u["role"] if u else "", request.remote_addr, action, detail,
                 ref, meta, device_name(request.user_agent.string))


def record_event(username, role, ip, action, detail="", ref=None, meta=None, device=""):
    eid = db.log(username, role, ip, action, detail, ref, meta, device)
    try:
        ai_watch(dict(id=eid, username=username, role=role, ip=ip, action=action, detail=detail, ref=ref,
                      meta=meta or {}, device=device, hour=_dt.datetime.now().hour))
    except Exception as ex:            # the watcher must never break the app
        print("AI watcher error:", ex)


# ---------------------------------------------------------------- notifications
def alert_config():
    try:
        saved = json.loads(db.settings().get("alerts") or "{}")
    except ValueError:
        saved = {}
    return {k: saved.get(k, default) for k, _, default, _ in ALERT_KINDS}


def notify(kind, title, body, link=None, user=None, dkey=None, severity=None, audience=None):
    """Create an alert. Who sees it comes from Settings → Alerts (or `audience`); `user` is told too."""
    kinds = {k: (d, s) for k, _, d, s in ALERT_KINDS}
    audience = audience or alert_config().get(kind, kinds.get(kind, ("master",))[0])
    if audience == "off":
        return None
    severity = severity or kinds.get(kind, (None, "info"))[1]
    nid = db.add_notification(kind, severity, title, body, link, audience, user, dkey)
    if nid and severity in ("warning", "critical") and db.settings().get("notify_mac") == "1":
        mac_notification(title, body)
    if nid:
        queue_email(nid)
    return nid


# ---------------------------------------------------------------- how alerts look (cards, timeline)
ALERT_LOOK = {  # kind -> (icon, short label)
    "edit_twice": ("refresh", "Edited twice"), "flip_flop": ("undo", "Change undone"),
    "sensitive_edit": ("key", "Key details changed"), "delete": ("trash", "Record deleted"),
    "mass_delete": ("trash", "Many deleted"), "record_anomaly": ("sparkles", "AI check"),
    "import_done": ("fileup", "Smart Import"), "bulk_export": ("download", "Big export"),
    "failed_logins": ("lock", "Wrong passwords"), "new_device": ("monitor", "New device"),
    "odd_hours": ("moon", "Unusual hours"), "activity_spike": ("pulse", "Busy day"),
    "access_probe": ("shield", "Blocked pages"), "blocked_device": ("shield", "Blocked device"),
    "user_changes": ("users", "Users"), "data_merge": ("sparkles", "Spelling clean-up"),
    "restore": ("history", "Backup restored"), "test": ("bell", "Test"), "usb_backup": ("usb", "USB backup"),
    "data_wipe": ("trash", "Data wipe"),
}
SEV_LABEL = {"critical": "Urgent", "warning": "Warning", "info": "Info"}
LEADING_SYMBOLS = re.compile(r"^[^\w\s(\"'“]+\s*")


def _when(ts, now):
    """'just now', '5 min ago', 'Yesterday 14:05', 'Mon 09:30', '28 Nov 2026' — and the day group."""
    try:
        t = _dt.datetime.strptime(ts, "%Y-%m-%d %H:%M:%S")
    except (TypeError, ValueError):
        return ts or "", "Older"
    secs, days = (now - t).total_seconds(), (now.date() - t.date()).days
    if days == 0:
        rel = "just now" if secs < 60 else f"{int(secs // 60)} min ago" if secs < 3600 else f"{int(secs // 3600)} h ago"
        return rel, "Today"
    if days == 1:
        return f"Yesterday {t:%H:%M}", "Yesterday"
    if days < 7:
        return f"{t:%a %H:%M}", "Earlier this week"
    return f"{t.day} {t:%b %Y}", "Older"


def alert_view(n, now=None):
    """Turn a stored alert into what the alert card shows."""
    now = now or _dt.datetime.now()
    icon, label = ALERT_LOOK.get(n["kind"], ("bell", "Alert"))
    body = (n["body"] or "").strip()
    more = 0
    m = re.search(r"\s*\(\+([\d,]+) more[^)]*\)\s*$", body)
    if m:
        more, body = int(m.group(1).replace(",", "")), body[:m.start()].strip()
    lead, items = body, []
    if ": " in body and "; " in body:
        head, rest = body.split(": ", 1)
        parts = [x.strip() for x in rest.split("; ") if x.strip()]
        if len(parts) >= 2 and len(head) < 90:
            lead = head
            for x in parts:
                h, _, d = x.partition(": ") if ": " in x else ("", "", x)
                g_ = re.match(r"GR\s+(\S+)\s+(.*)", h)
                items.append(dict(gr=g_.group(1) if g_ else "", name=g_.group(2) if g_ else "", head="" if g_ else h, detail=d))
    when, group = _when(n["ts"], now)
    return dict(id=n["id"], sev=n["severity"] if n["severity"] in SEV_LABEL else "info", sev_label=SEV_LABEL.get(n["severity"], "Info"),
                icon=icon, label=label, title=LEADING_SYMBOLS.sub("", n["title"] or "").strip() or label,
                lead=lead, rows=items, more=more, when=when, group=group, ts=n["ts"], link=n["link"] or "",
                seen=bool(n["seen"]) if "seen" in n.keys() else True, kind=n["kind"])


# ---------------------------------------------------------------- email alerts
import queue  # noqa: E402
import smtplib  # noqa: E402
import ssl  # noqa: E402
from email.message import EmailMessage  # noqa: E402
from html import escape as html_escape  # noqa: E402

EMAIL_QUEUE = queue.Queue()
EMAIL_STATE = {"thread": None}
EMAIL_WINDOW = 30            # seconds: alerts arriving close together go out as one email
EMAIL_PER_HOUR = 20          # safety limit per person
EMAIL_SENT = {}              # username -> send times (for the limit)
EMAIL_RE = re.compile(r"[^@\s]+@[^@\s]+\.[A-Za-z]{2,}")


def queue_email(nid):
    if db.settings().get("email_on") != "1":
        return
    if EMAIL_STATE["thread"] is None:
        EMAIL_STATE["thread"] = threading.Thread(target=email_worker, daemon=True)
        EMAIL_STATE["thread"].start()
    EMAIL_QUEUE.put(nid)


def email_worker():
    while True:
        batch = [EMAIL_QUEUE.get()]
        deadline = time.time() + EMAIL_WINDOW
        while True:
            left = deadline - time.time()
            if left <= 0:
                break
            try:
                batch.append(EMAIL_QUEUE.get(timeout=left))
            except queue.Empty:
                break
        try:
            send_alert_emails(batch)
        except Exception as ex:          # never let email problems stop the app
            print("Email error:", ex)


def app_base_url():
    S = db.settings()
    return (S.get("app_url") or f"http://{lan_ip()}:{S['port']}").rstrip("/")


def email_recipients(n):
    """Active users with an email address who are allowed to see this alert and want this level."""
    out = []
    for u in db.users():
        level = u["email_level"] or "warning"
        if not u["active"] or not u["email"] or level == "off":
            continue
        if SEV_RANK.get(n["severity"], 0) < LEVEL_MIN.get(level, 1):
            continue
        lvl, aud = LEVEL.get(u["role"], 1), n["audience"]
        if aud == "all" or (aud == "admin" and lvl >= 2) or (aud == "master" and lvl >= 3) or n["username"] == u["username"]:
            out.append(u)
    return out


def smtp_connect():
    S = db.settings()
    host, sec = S["smtp_host"].strip(), S["smtp_security"]
    port = int(S["smtp_port"] or (465 if sec == "ssl" else 587))
    if not host:
        raise RuntimeError("No email server has been set up yet (Settings → Email alerts).")
    ctx = ssl.create_default_context()
    if sec == "ssl":
        s = smtplib.SMTP_SSL(host, port, timeout=20, context=ctx)
    else:
        s = smtplib.SMTP(host, port, timeout=20)
        if sec == "starttls":
            s.starttls(context=ctx)
    if S["smtp_user"]:
        s.login(S["smtp_user"], db.smtp_password())
    return s


def build_email(to_addr, name, items, subject=None, intro=None):
    S = db.settings()
    base = app_base_url()
    school = S["school_name"]
    colors = {"info": "#2563eb", "warning": "#d97706", "critical": "#dc2626"}
    subject = subject or (f"[{school}] {items[0]['title']}" if len(items) == 1
                          else f"[{school}] {len(items)} new alerts — {items[0]['title']}")
    intro = intro or f"Hello {name}, the GR Finder noticed {'something' if len(items) == 1 else f'{len(items)} things'} you should know about:"
    text = [intro, ""]
    cards = []
    for n in items:
        link = base + (n["link"] or "/notifications") if (n["link"] or "/").startswith("/") else base
        text += [f"• {n['title']}", f"  {n['body']}", f"  {n['ts']} — {link}", ""]
        cards.append(
            f'<div style="border-left:5px solid {colors.get(n["severity"], "#2563eb")};background:#f8fafc;'
            f'border-radius:8px;padding:12px 14px;margin:10px 0"><b style="font-size:15px">{html_escape(n["title"])}</b>'
            f'<div style="margin:6px 0;color:#334155">{html_escape(n["body"])}</div>'
            f'<div style="font-size:12px;color:#64748b">{html_escape(n["ts"])} · '
            f'<a href="{html_escape(link)}" style="color:{S["color"]}">Open in GR Finder</a></div></div>')
    footer = (f"You get these emails because your GR Finder account ({name}) has email alerts switched on. "
              f"Change this under My Account. Links open on the school Wi-Fi: {base}")
    text += ["—", footer]
    html = (f'<div style="font-family:-apple-system,Segoe UI,Arial,sans-serif;max-width:600px;margin:auto;color:#0f172a">'
            f'<div style="background:{S["color"]};color:#fff;padding:16px 20px;border-radius:12px 12px 0 0">'
            f'<b style="font-size:18px">🏫 {html_escape(school)}</b><br><span style="opacity:.85">GR Finder alerts</span></div>'
            f'<div style="border:1px solid #e2e8f0;border-top:0;padding:18px 20px;border-radius:0 0 12px 12px">'
            f'<p>{html_escape(intro)}</p>{"".join(cards)}'
            f'<p style="font-size:12px;color:#64748b;margin-top:18px">{html_escape(footer)}</p></div></div>')
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = f"{school} GR Finder <{S['smtp_from'] or S['smtp_user']}>"
    msg["To"] = to_addr
    msg.set_content("\n".join(text))
    msg.add_alternative(html, subtype="html")
    return msg


def send_alert_emails(nids):
    S = db.settings()
    if S.get("email_on") != "1" or not S.get("smtp_host"):
        return 0
    per_user = {}
    for nid in nids:
        n = db.notification(nid)
        if n:
            for u in email_recipients(n):
                per_user.setdefault(u["username"], (u, []))[1].append(n)
    now = time.time()
    sent, errors, limited = 0, [], []
    jobs = []
    for name, (u, items) in per_user.items():
        times = [t for t in EMAIL_SENT.get(name, []) if now - t < 3600]
        EMAIL_SENT[name] = times
        if len(times) >= EMAIL_PER_HOUR:
            limited.append(name)
            continue
        items.sort(key=lambda n: (-SEV_RANK.get(n["severity"], 0), -n["id"]))
        jobs.append((u, items))
    if jobs:
        try:
            with smtp_connect() as s:
                for u, items in jobs:
                    try:
                        s.send_message(build_email(u["email"], u["username"], items))
                        EMAIL_SENT[u["username"]].append(now)
                        sent += 1
                    except smtplib.SMTPException as ex:
                        errors.append(f"{u['email']}: {ex}")
        except Exception as ex:
            errors.append(friendly_email_error(ex))
    stamp = _dt.datetime.now().strftime("%d/%m %H:%M")
    if jobs or limited:
        db.save_settings({"email_status": f"{stamp} — sent {sent} email{'s' if sent != 1 else ''}"
                          + (f"; {len(limited)} skipped (more than {EMAIL_PER_HOUR} an hour)" if limited else "")
                          + (f"; problem: {errors[0][:220]}" if errors else "")})
    if errors:
        db.log("-", "", "", "Email failed", errors[0][:400])
    return sent


def friendly_email_error(ex):
    if isinstance(ex, smtplib.SMTPAuthenticationError):
        return ("The email account refused the username / password. For Gmail: turn on 2-Step Verification, "
                "then create an App Password (Google Account → Security → App passwords) and paste that "
                "16-letter password here — your normal Gmail password will not work.")
    if isinstance(ex, (socket.gaierror, ConnectionRefusedError, socket.timeout, TimeoutError, OSError)) \
            and not isinstance(ex, smtplib.SMTPException):
        return (f"Could not reach the email server ({ex}). Check the server name and port, the security "
                "setting (SSL for port 465, STARTTLS for 587), and that this laptop is online.")
    return str(ex)


def mac_notification(title, body):
    if sys.platform != "darwin":
        return
    q = lambda s: '"' + str(s).replace("\\", "\\\\").replace('"', '\\"')[:220] + '"'
    try:
        subprocess.Popen(["osascript", "-e", f"display notification {q(body)} with title {q(title)} "
                                             f"subtitle {q(g_settings_name())} sound name \"Glass\""],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except OSError:
        pass


def g_settings_name():
    return db.settings().get("school_name", "SMC School") + " · GR Finder"


# ---------------------------------------------------------------- the AI model (learned from the register)
_MODEL = {"m": None, "key": None}


def ai_model(force=False):
    """Learns from all student records; re-learns after the data changes (at most once a minute)."""
    k = db.version
    m = _MODEL["m"]
    sens = db.settings().get("ai_sensitivity", "normal")
    if force or m is None or m.sens != sens or (_MODEL["key"] != k and time.time() - m.built > 60):
        _MODEL["m"] = ai.RecordModel(db.all_students(), parse_stored_date, sens)
        _MODEL["key"] = k
    return _MODEL["m"]


def student_label(r):
    return f"GR {r['grno']} {(r['firstname'] or '').title()} {(r['surname'] or '').title()}".strip()


def same(a, b):
    """Equal apart from capital letters / spaces (so tidying 'barot' → 'Barot' is not a real change)."""
    return " ".join(str(a or "").lower().split()) == " ".join(str(b or "").lower().split())


DATA_ACTIONS = ("Student edited", "Students added", "Student deleted", "Smart import", "Export", "AI clean-up")


def ai_watch(ev):
    """Looks at every event and raises alerts when something is abnormal."""
    act, user, sid = ev["action"], ev["username"], ev["ref"]
    if db.settings().get("ai_watch_on", "1") != "1":      # switched off in Services
        return
    sens = db.settings().get("ai_sensitivity", "normal")
    today = _dt.date.today().isoformat()
    who = f"{user} ({ROLES.get(ev['role'], ev['role'] or '?')})" if ev["role"] else user

    if act == "Student edited" and sid:
        meta, link = ev["meta"], url_for("edit", sid=int(sid))
        edits = db.q("SELECT * FROM activity WHERE action='Student edited' AND ref=? "
                     "AND ts >= datetime('now','localtime','-1 day') ORDER BY id", str(sid))
        if len(edits) >= 2:
            editors = sorted({e["username"] for e in edits})
            notify("edit_twice", f"✏️ Record edited {len(edits)} times in 24 hours",
                   f"{meta.get('label', 'GR ?')} was edited {len(edits)} times (by {', '.join(editors)}). "
                   f"Latest change by {user}: {ev['detail'].split(' — ', 1)[-1]}", link,
                   dkey=f"edit2:{sid}:{len(edits)}")
        prev = db.q("SELECT meta FROM activity WHERE action='Student edited' AND ref=? AND id < ? "
                    "ORDER BY id DESC LIMIT 1", str(sid), ev["id"])
        if prev and prev[0]["meta"]:
            before = json.loads(prev[0]["meta"]).get("changes", {})
            undone = [f for f, (old, new) in meta.get("changes", {}).items()
                      if f in before and same(before[f][0], new) and same(before[f][1], old) and not same(old, new)]
            if undone:
                notify("flip_flop", "↩️ A change was undone",
                       f"{meta.get('label')}: {', '.join(dict(FIELDS)[f] for f in undone)} changed and then "
                       f"changed back by {user}. Please check which value is correct.", link,
                       dkey=f"flip:{sid}:{ev['id']}")
        sens_fields = [f for f, (old, new) in meta.get("changes", {}).items()
                       if f in ("grno", "surname", "firstname", "dob") and not same(old, new)]
        if sens_fields:
            notify("sensitive_edit", "🔐 Important details changed",
                   f"{who} changed {', '.join(dict(FIELDS)[f] for f in sens_fields)} of {meta.get('label')}: "
                   + "; ".join(f"'{meta['changes'][f][0]}' → '{meta['changes'][f][1]}'" for f in sens_fields),
                   link, dkey=f"sens:{ev['id']}")
        check_new_records([int(sid)], who, f"edit:{ev['id']}")

    elif act == "Students added":
        check_new_records(ev["meta"].get("ids", []), who, f"add:{ev['id']}")

    elif act == "Smart import":
        m = ev["meta"]
        notify("import_done", "📥 Smart Import finished",
               f"{who} imported {m.get('added', 0)} students from {m.get('file', 'a file')}"
               + (f" and updated {m['updated']}" if m.get("updated") else "") + ".",
               url_for("search"), dkey=f"imp:{ev['id']}")
        check_new_records(m.get("ids", []), who, f"imp:{ev['id']}")

    elif act == "Student deleted":
        notify("delete", "🗑️ Student record deleted", f"{who} deleted {ev['meta'].get('label', 'a record')}.",
               url_for("logs", action="Student deleted"), dkey=f"del:{ev['id']}")
        n = db.q("SELECT COUNT(*) c FROM activity WHERE action='Student deleted' AND username=? "
                 "AND ts >= datetime('now','localtime','-10 minutes')", user)[0]["c"]
        if n >= 3:
            notify("mass_delete", "🚨 Many records deleted", f"{who} deleted {n} students in the last 10 minutes. "
                   "If this was not planned, check Activity Logs — a backup is in Settings → Backups.",
                   url_for("logs", action="Student deleted"), dkey=f"mass:{user}:{n // 3}:{today}")

    elif act == "Export" and ev["meta"].get("count", 0) >= 300:
        notify("bulk_export", "⬇️ Large export", f"{who} downloaded {ev['meta']['count']:,} student records "
               f"from {ev['ip']} ({ev['device']}).", url_for("logs", action="Export"), dkey=f"exp:{ev['id']}")

    elif act == "Login failed":
        n = db.q("SELECT COUNT(*) c FROM activity WHERE action='Login failed' AND ip=? "
                 "AND ts >= datetime('now','localtime','-1 hour')", ev["ip"])[0]["c"]
        if n >= 3:
            tried = sorted({r["username"] for r in db.q(
                "SELECT username FROM activity WHERE action='Login failed' AND ip=? "
                "AND ts >= datetime('now','localtime','-1 hour')", ev["ip"])})
            notify("failed_logins", "🚨 Repeated wrong passwords",
                   f"{n} wrong passwords in the last hour from {ev['ip']} ({ev['device']}). "
                   f"Usernames tried: {', '.join(tried)}.", url_for("monitor"),
                   dkey=f"fail:{ev['ip']}:{n // 5}:{today}")

    elif act == "Login":
        past = db.q("SELECT ip, device, ts FROM activity WHERE action='Login' AND username=? AND id < ?",
                    user, ev["id"])
        if past and not any(p["ip"] == ev["ip"] and (p["device"] or ev["device"]) == ev["device"] for p in past):
            notify("new_device", "📱 Login from a new device",
                   f"{user} logged in from a new device: {ev['device']} at {ev['ip']}. "
                   "If this wasn't them, change their password in Users.", url_for("monitor"), user=user,
                   dkey=f"dev:{user}:{ev['ip']}:{ev['device']}")
        hours = [int(p["ts"][11:13]) for p in past if p["ts"]]
        odd = ai.hour_unusual(hours, ev["hour"], sens)
        if odd:
            notify("odd_hours", "🌙 Login at an unusual time", f"{who} logged in {odd}.", url_for("monitor"),
                   dkey=f"odd:{user}:{today}")

    elif act == "Access denied":
        n = db.q("SELECT COUNT(*) c FROM activity WHERE action='Access denied' AND username=? "
                 "AND ts >= datetime('now','localtime','-30 minutes')", user)[0]["c"]
        if n >= 3:
            notify("access_probe", "🚫 Trying to open blocked pages",
                   f"{who} tried to open pages their access level doesn't allow {n} times in 30 minutes "
                   f"(latest: {ev['detail']}).", url_for("logs", user=user), dkey=f"probe:{user}:{today}")

    elif act == "Blocked device":
        notify("blocked_device", "⛔ Blocked device tried to connect",
               f"{ev['ip']} ({ev['device'] or 'unknown device'}) is not in the allowed IP list.",
               url_for("monitor"), dkey=f"blk:{ev['ip']}:{today}")

    elif act in ("User added", "User changed", "User deleted", "Password changed"):
        target = ev["meta"].get("target")
        if target and target != user:
            notify("user_changes", f"👥 {act}", f"{who}: {ev['detail']}", url_for("users"),
                   user=target if act != "User deleted" else None, dkey=f"usr:{ev['id']}")

    elif act == "AI clean-up":
        notify("data_merge", "🧹 Spelling clean-up applied", f"{who}: {ev['detail']}", url_for("insights"),
               dkey=f"merge:{ev['id']}")

    # learned behaviour: unusual amount of work, or data changes at an odd hour
    if act in DATA_ACTIONS and act != "Export":
        rows = db.q("SELECT substr(ts,1,10) d, COUNT(*) c FROM activity WHERE username=? AND action IN "
                    f"({','.join('?' * len(DATA_ACTIONS))}) AND ts >= date('now','localtime','-60 days') "
                    "GROUP BY d", user, *DATA_ACTIONS)
        past = [r["c"] for r in rows if r["d"] != today]
        now_n = sum(r["c"] for r in rows if r["d"] == today)
        spike = ai.activity_spike(past, now_n, sens)
        if spike:
            notify("activity_spike", "📈 Unusual amount of changes", f"{who}: {spike}.",
                   url_for("logs", user=user), dkey=f"spike:{user}:{today}")
        hrs = [int(r["ts"][11:13]) for r in db.q(
            "SELECT ts FROM activity WHERE username=? AND action IN ('Login', 'Student edited', 'Students added') "
            "AND id < ? ORDER BY id DESC LIMIT 400", user, ev["id"])]
        odd = ai.hour_unusual(hrs, ev["hour"], sens)
        if odd and act in ("Student deleted", "Student edited", "Smart import"):
            notify("odd_hours", "🌙 Changes at an unusual time", f"{who} made changes ({act.lower()}) {odd}.",
                   url_for("logs", user=user), dkey=f"oddw:{user}:{today}")


def check_new_records(ids, who, dk):
    """Run the AI over new / edited records and raise one alert listing anything unusual."""
    if not ids:
        return
    m = ai_model()
    found = []
    for sid in ids[:2000]:
        r = db.get(sid)
        if not r:
            continue
        for h in m.hints({k: r[k] for k in FIELD_KEYS}, exclude_id=sid, include_spelling=False):
            found.append((r, h))
    if found:
        r0 = found[0][0]
        body = "; ".join(f"{student_label(r)}: {h['msg']}" for r, h in found[:4])
        more = f" (+{len(found) - 4} more — see AI Insights)" if len(found) > 4 else ""
        notify("record_anomaly", f"🤖 AI noticed {len(found)} unusual detail{'s' if len(found) != 1 else ''}",
               f"After a change by {who}: {body}{more}",
               url_for("edit", sid=r0["id"]) if len(found) == 1 else url_for("insights"), dkey=f"anom:{dk}")


BAD_ACTIONS = {"Login failed", "Student deleted", "User deleted", "Access denied", "Blocked device", "Signed out by Master"}
FORCE_OUT = {}  # username -> time; sessions that logged in before this are signed out
FAILED_LOGINS = {}  # ip -> timestamps of recent wrong passwords


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    ip = request.remote_addr
    fails = [t for t in FAILED_LOGINS.get(ip, []) if time.time() - t < 300]
    FAILED_LOGINS[ip] = fails
    if request.method == "POST" and len(fails) >= 5:
        error = "Too many wrong attempts. Try again in 5 minutes."
        record_event(request.form.get("username", "")[:40], "", ip, "Login failed", "Blocked: too many attempts",
                     device=device_name(request.user_agent.string))
    elif request.method == "POST":
        name = request.form["username"].strip()
        u = db.check_login(name, request.form["password"])
        known = db.user(name)
        record_event(name[:40], u["role"] if u else (known["role"] if known else ""), ip,
                     "Login" if u else "Login failed",
                     "" if u else ("Account disabled" if known and not known["active"] else
                                   "Wrong password" if known else "Unknown username"),
                     device=device_name(request.user_agent.string))
        if u:
            FAILED_LOGINS.pop(ip, None)
            session.clear()
            session["user"] = u["username"]
            session["pv"] = u["pwhash"][:16]
            session["at"] = time.time()
            session.permanent = bool(request.form.get("remember"))   # 30 days, else until the browser closes
            nxt = request.args.get("next", "")
            return redirect(nxt if nxt.startswith("/") and not nxt.startswith("//") else url_for("dashboard"))
        fails.append(time.time())
        error = "Wrong username or password (or the account is disabled)"
    return render_template("login.html", error=error, has_pic=bool(db.blob("login_pic")),
                           last_user=request.form.get("username", "").strip()[:40] if request.method == "POST" else "")


@app.route("/logout")
def logout():
    u = db.user(session.get("user", ""))
    if u:
        db.log(u["username"], u["role"], request.remote_addr, "Logout")
        ONLINE.pop((u["username"], request.remote_addr), None)
    session.clear()
    return redirect(url_for("login"))


@app.route("/logo")
def logo():
    S = g.S
    if not S["logo"]:
        abort(404)
    return Response(base64.b64decode(S["logo"]), mimetype=S["logo_type"],
                    headers={"Cache-Control": "max-age=604800"})


@app.route("/icon")
def icon():
    if g.S["logo"]:
        return logo()
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" '
           f'fill="{g.S["color"]}"/><text x="32" y="42" font-size="24" font-family="Helvetica,Arial" '
           'font-weight="bold" fill="#fff" text-anchor="middle">GR</text></svg>')
    return Response(svg, mimetype="image/svg+xml", headers={"Cache-Control": "max-age=86400"})


@app.route("/favicon.ico")
def favicon():
    return redirect(url_for("icon", v=g.S["logo_ver"]))


def sniff_image(data):
    for sig, mime in ((b"\x89PNG", "image/png"), (b"\xff\xd8", "image/jpeg"), (b"GIF8", "image/gif")):
        if data.startswith(sig):
            return mime
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    if data[4:8] == b"ftyp" and data[8:12] in (b"heic", b"heix", b"mif1", b"hevc", b"msf1", b"heim"):
        return "image/heic"
    return None


def prepare_photo(data, max_px):
    """Check an uploaded photo and make big ones smaller (macOS 'sips'). Returns (mime, bytes)."""
    mime = sniff_image(data)
    if not mime:
        raise Bad("Please choose a photo (JPG, PNG, WebP or an iPhone photo).")
    if sys.platform == "darwin" and (len(data) > 350_000 or mime == "image/heic"):
        with tempfile.TemporaryDirectory() as tmp:
            src, out = os.path.join(tmp, "photo"), os.path.join(tmp, "small.jpg")
            with open(src, "wb") as fh:
                fh.write(data)
            try:
                subprocess.run(["sips", "-Z", str(max_px), "-s", "format", "jpeg", "-s", "formatOptions", "82",
                                src, "--out", out], capture_output=True, timeout=90)
                if os.path.exists(out) and os.path.getsize(out) > 0:
                    with open(out, "rb") as fh:
                        return "image/jpeg", fh.read()
            except (OSError, subprocess.SubprocessError):
                pass
    if mime == "image/heic":
        raise Bad("This photo type can't be shown in a browser — please choose a JPG or PNG.")
    if len(data) > 5 * 1024 * 1024:
        raise Bad("That picture is too big (max 5 MB).")
    return mime, data


def send_blob(key, max_age=604800):
    b = db.blob(key)
    if not b:
        abort(404)
    return Response(bytes(b["data"]), mimetype=b["mime"],
                    headers={"Cache-Control": f"max-age={max_age}", "X-Content-Type-Options": "nosniff"})


@app.route("/login-picture")
def login_picture():
    return send_blob("login_pic")


@app.route("/avatar/<name>")
@need("local")
def avatar(name):
    return send_blob(f"avatar:{name}")


# ---------------------------------------------------------------- students
# ---------------------------------------------------------------- dashboard data
_HEALTH = {"key": None, "val": None}


def health_scan():
    """(total, problem rows, counts per problem) — cached until a student record changes."""
    if _HEALTH["key"] == db.version and _HEALTH["val"] is not None:
        return _HEALTH["val"]
    students = db.all_students()
    gr_count = {}
    for r in students:
        k = (r["grno"] or "").strip()
        if k:
            gr_count[k] = gr_count.get(k, 0) + 1
    problems, counts = [], {}
    for r in students:
        _, errs = check_record({k: r[k] for k in FIELD_KEYS}, "mdy")
        if gr_count.get((r["grno"] or "").strip(), 0) > 1 and "grno" not in errs:
            errs["dupgr"] = f"GR No. used {gr_count[r['grno'].strip()]} times"
        if errs:
            problems.append(dict(r, errs=errs))
            for k in errs:
                counts[k] = counts.get(k, 0) + 1
    _HEALTH.update(key=db.version, val=(len(students), problems, counts))
    return _HEALTH["val"]


DONUT_COLORS = ["var(--d1)", "var(--d2)", "var(--d3)", "var(--d4)", "var(--d5)", "var(--d6)"]


def _donut(rows, top=5):
    """rows: [(label, n)] → segments for an SVG ring chart (circle r=40, length 251.33)."""
    rows = [(l, n) for l, n in rows if n]
    head = rows[:top]
    rest = sum(n for _, n in rows[top:])
    if rest:
        head.append(("Others", rest))
    total = sum(n for _, n in head) or 1
    C, off, out = 251.327, 0.0, []
    for i, (label, n) in enumerate(head):
        ln = C * n / total
        out.append(dict(label=label, n=n, pct=round(100 * n / total, 1), dash=f"{max(ln - 1.2, 0.01):.2f} {C:.2f}",
                        off=f"{-off:.2f}", color=DONUT_COLORS[i % len(DONUT_COLORS)]))
        off += ln
    return out


def dash_data():
    """Everything the dashboard widgets show (each query is quick)."""
    c, now = db.conn, _dt.datetime.now()
    one = lambda sql, *a: c.execute(sql, a).fetchone()[0] or 0
    total = db.count()
    studying = one("SELECT COUNT(*) FROM students WHERE TRIM(COALESCE(dol,''))=''")
    added_month = one("SELECT COUNT(*) FROM students WHERE created_at >= datetime('now','start of month')")
    added_week = one("SELECT COUNT(*) FROM students WHERE created_at >= datetime('now','-7 days')")
    edits_week = one("SELECT COUNT(*) FROM activity WHERE action='Student edited' AND ts >= datetime('now','localtime','-7 days')")
    edits_prev = one("SELECT COUNT(*) FROM activity WHERE action='Student edited' AND ts >= datetime('now','localtime','-14 days') "
                     "AND ts < datetime('now','localtime','-7 days')")
    h_total, problems, counts = health_scan()
    labels = dict(FIELDS, dupgr="Duplicate GR No.")
    std = {r[0]: r[1] for r in c.execute("SELECT standard_in, COUNT(*) FROM students WHERE TRIM(standard_in)<>'' GROUP BY standard_in")}
    by_std = [dict(s=s, n=std.get(s, 0)) for s in STANDARDS]
    rel = [(r[0].title() if r[0] else "Not given", r[1]) for r in c.execute(
        "SELECT LOWER(TRIM(religion)) r, COUNT(*) n FROM students GROUP BY r ORDER BY n DESC")]
    places = [dict(p=r[0].title(), n=r[1]) for r in c.execute(
        "SELECT LOWER(TRIM(birthplace)) p, COUNT(*) n FROM students WHERE TRIM(birthplace)<>'' GROUP BY p ORDER BY n DESC LIMIT 6")]
    md = f"{now.month}/{now.day}/"
    adm_today = [dict(r) for r in c.execute(
        "SELECT id, grno, firstname, surname, doa FROM students WHERE doa LIKE ? ORDER BY substr(doa,-4) DESC LIMIT 6", (md + "%",))]
    adm_today_n = one("SELECT COUNT(*) FROM students WHERE doa LIKE ?", md + "%")
    born_today_n = one("SELECT COUNT(*) FROM students WHERE dob LIKE ?", md + "%")
    first_year = one("SELECT MIN(substr(doa,-4)) FROM students WHERE doa LIKE ?", md + "%")
    backups = list_backups()
    usb = [v for v in _usb_state().values() if v.get("last")]
    usb_last = max((v["last"] for v in usb), default=None)
    seen = time.time()
    online = len({k[0] for k, v in ONLINE.items() if seen - v["seen"] < 300})
    return dict(
        total=total, studying=studying, left=total - studying, added_month=added_month, added_week=added_week,
        edits_week=edits_week, edits_prev=edits_prev, health_pct=round(100 * (h_total - len(problems)) / h_total, 1) if h_total else 100,
        health_bad=len(problems), health_top=[(k, labels.get(k, k), n) for k, n in sorted(counts.items(), key=lambda kv: -kv[1])[:4]],
        by_std=by_std, std_max=max([x["n"] for x in by_std] + [1]), religion=_donut(rel), places=places,
        place_max=max([x["n"] for x in places] + [1]), adm_today=adm_today, adm_today_n=adm_today_n,
        born_today_n=born_today_n, first_year=first_year, today=f"{now.day} {now:%B}",
        last_backup=backups[0]["when"] if backups else None, backup_count=len(backups), usb_last=usb_last,
        usb_on=g.S.get("usb_on") == "1", online=online, uptime=uptime_txt(),
        wifi=f"http://{lan_ip()}:{g.S['port']}" if g.S["lan_access"] == "1" else "",
    )

@app.route("/")
@need("local")
def dashboard():
    top = [n for n in db.notifications_for(g.user["username"], LEVEL[g.user["role"]], only_unread=True, limit=30)
           if n["severity"] in ("warning", "critical")][:3]
    now = _dt.datetime.now()
    feed = []
    if LEVEL[g.user["role"]] >= LOGS_LEVEL.get(g.S.get("logs_access"), 3):
        feed = db.q("SELECT * FROM activity " + ("" if LEVEL[g.user["role"]] >= 2 else "WHERE username=? ") +
                    "ORDER BY id DESC LIMIT 8", *(() if LEVEL[g.user["role"]] >= 2 else (g.user["username"],)))
    return render_template("dashboard.html", s=db.stats(), top_alerts=[alert_view(n, now) for n in top],
                           d=dash_data(), feed=feed, feed_full=LEVEL[g.user["role"]] >= 2)


@app.route("/search")
@need("local")
def search():
    return render_template("search.html", q=request.args.get("q", ""), modes=SEARCH_MODES,
                           mode=request.args.get("mode", "All"), std=request.args.get("std", ""))


@app.route("/api/search")
@need("local")
def api_search():
    q, mode, std = request.args.get("q", ""), request.args.get("mode", "All"), request.args.get("std", "")
    understood, extra = [], {}
    if mode == "All" and q.strip():
        extra, rest, understood = ai.parse_query(q, norm_std, ai_model().is_place)
        if extra:
            q, std = rest, std or extra.get("std", "")
    try:
        limit = max(1, min(500, int(request.args.get("limit", 500))))
    except ValueError:
        limit = 500
    total, rows = db.search(q, mode, std, limit=limit, extra=extra)
    suggest = None
    if total == 0 and q.strip() and mode != "GR No.":
        suggest = ai_model().did_you_mean(q)
    return jsonify(total=total, rows=[dict(r) for r in rows], understood=understood, suggest=suggest)


@app.route("/api/ai/hints", methods=["POST"])
@need("admin")
def api_ai_hints():
    data = request.get_json(silent=True) or {}
    vals = {k: str(data.get("vals", {}).get(k, ""))[:100] for k in FIELD_KEYS}
    rec, _ = check_record(vals, "dmy")
    sid = data.get("id")
    hints = ai_model().hints(rec, exclude_id=int(sid) if str(sid).isdigit() else None)
    for h in hints:
        if h.get("id"):
            h["link"] = url_for("edit", sid=h["id"])
    return jsonify(hints=hints)


# ---------------------------------------------------------------- AI insights
@app.route("/insights")
@need("admin")
def insights():
    m = ai_model()
    tab = request.args.get("tab", "spelling")
    field = request.args.get("field", "birthplace") if request.args.get("field") in ai.SPELL_FIELDS else "birthplace"
    ctx = dict(m=m, tab=tab, field=field, spell_fields=ai.SPELL_FIELDS, labels=dict(FIELDS))
    if tab == "spelling":
        ctx["clusters"] = m.clusters(field)
    elif tab == "unusual":
        ctx["anoms"], ctx["anom_total"] = m.anomalies(150)
    elif tab == "dupes":
        ctx["dupes"], ctx["dupe_total"] = m.duplicate_groups(150)
    elif tab == "users" and g.user["role"] == "master":
        profiles = []
        for u in db.users():
            logins = db.q("SELECT ts, ip, device FROM activity WHERE action='Login' AND username=?", u["username"])
            hours = [int(r["ts"][11:13]) for r in logins]
            hist = [hours.count(h) for h in range(24)]
            days = db.q("SELECT substr(ts,1,10) d, COUNT(*) c FROM activity WHERE username=? AND action IN "
                        f"({','.join('?' * len(DATA_ACTIONS))}) GROUP BY d", u["username"], *DATA_ACTIONS)
            profiles.append(dict(u=u, logins=len(logins), hist=hist, mx=max(hist) or 1,
                                 usual=ai.usual_hours(hours) if hours else "not learned yet",
                                 devices=len({(r["ip"], r["device"]) for r in logins}),
                                 per_day=(sum(d["c"] for d in days) / len(days)) if days else 0,
                                 learned=len(hours) >= 15))
        ctx["profiles"] = profiles
    return render_template("insights.html", **ctx)


@app.route("/insights/merge", methods=["POST"])
@need("admin")
def insights_merge():
    field = request.form.get("field")
    raws = request.form.getlist("raw")
    canon = norm_text(request.form.get("canon", ""))
    if field not in ai.SPELL_FIELDS or not raws or not canon:
        abort(400)
    known = {raw for k in ai_model().raw[field].values() for raw in k}
    raws = [r for r in raws if r in known]          # only spellings that really exist
    if not raws:
        abort(400)
    make_backup("before-cleanup")
    n = db.merge_spelling(field, raws, canon)
    audit("AI clean-up", f"{dict(FIELDS)[field]}: {n} records → '{canon}' "
          f"(was: {', '.join(sorted({r.strip() for r in raws if r.strip().lower() != canon.lower()})[:12])})",
          meta={"field": field, "canon": canon, "count": n})
    _MODEL["m"] = None
    flash(f"✓ {n} records now say '{canon}'. A backup was made first.")
    return redirect(url_for("insights", tab="spelling", field=field))


@app.route("/add", methods=["GET", "POST"])
@need("admin")
def add():
    prev = []
    if request.method == "POST":
        cols = {k: request.form.getlist(k + "[]") for k in FIELD_KEYS}
        raws = [{k: cols[k][i] if i < len(cols[k]) else "" for k in FIELD_KEYS} for i in range(len(cols["grno"]))]
        raws = [r for r in raws if any(clean(v) for v in r.values())]
        checked, seen, bad_rows = [], set(), 0
        for raw in raws:
            rec, errs = check_record(raw, "dmy")
            g_ = rec["grno"]
            if g_ and "grno" not in errs:
                dup = db.find_gr(g_)
                if g_ in seen:
                    errs["grno"] = "Repeated in this list"
                elif dup:
                    errs["grno"] = f"Already belongs to {(dup['firstname'] or '').title()} {(dup['surname'] or '').title()}"
                seen.add(g_)
            bad_rows += bool(errs)
            checked.append((raw, rec, errs))
        if not raws:
            flash("Nothing to save — all rows were empty.", "error")
        elif bad_rows:
            flash(f"Nothing saved — {bad_rows} of {len(raws)} row{'s' if len(raws) != 1 else ''} "
                  "need fixing (shown in red). Every entry must be complete and correct.", "error")
            prev = [{"vals": {k: (norm_date(rec[k], 'mdy').isoformat() if k in DATE_FIELDS and rec[k] and k not in errs
                                  else (raw[k] if k in DATE_FIELDS else rec[k])) for k in FIELD_KEYS},
                     "errs": errs} for raw, rec, errs in checked]
        else:
            recs = [rec for _, rec, _ in checked]
            ids = db.insert_many(recs)
            audit("Students added", f"{len(recs)}: " + ", ".join(
                f"GR {r['grno']} {r['firstname'].title()} {r['surname'].title()}" for r in recs[:30]),
                meta={"ids": ids})
            flash(f"✓ Saved {len(recs)} student{'s' if len(recs) != 1 else ''}: "
                  + ", ".join(f"GR {r['grno']} {r['firstname'].title()}" for r in recs[:10])
                  + (" …" if len(recs) > 10 else ""))
            return redirect(url_for("add"))
    return render_template("add.html", prev=prev)


@app.route("/student/<int:sid>", methods=["GET", "POST"])
@need("local")
def edit(sid):
    r = db.get(sid) or abort(404)
    stored = {k: r[k] or "" for k in FIELD_KEYS}
    if request.method == "POST":
        if LEVEL[g.user["role"]] < LEVEL["admin"]:
            abort(403)
        raw = {k: request.form.get(k, "") for k in FIELD_KEYS}
        rec, errs = check_record(raw, "dmy")
        if rec["grno"] and "grno" not in errs and (dup := db.find_gr(rec["grno"], exclude_id=sid)):
            errs["grno"] = f"Already belongs to {(dup['firstname'] or '').title()} {(dup['surname'] or '').title()}"
        if not errs:
            changes = [f"{dict(FIELDS)[k]}: '{stored[k]}' → '{rec[k]}'" for k in FIELD_KEYS if stored[k] != rec[k]]
            db.update(sid, rec)
            if changes:
                audit("Student edited", f"GR {r['grno']} {(r['firstname'] or '').title()} {(r['surname'] or '').title()} — "
                      + "; ".join(changes), ref=sid,
                      meta={"label": student_label(rec), "grno": rec["grno"],
                            "changes": {k: [stored[k], rec[k]] for k in FIELD_KEYS if stored[k] != rec[k]}})
            flash(f"✓ Saved GR {rec['grno']}")
            return redirect(url_for("edit", sid=sid))
        flash("Not saved — please fix the boxes in red.", "error")
        vals, types = {}, {}
        for k in FIELD_KEYS:
            d = parse_any_date(raw[k]) if k in DATE_FIELDS and k not in errs else None
            vals[k] = d.isoformat() if d else (raw[k] if k in DATE_FIELDS else rec[k])
            types[k] = "date" if (k in DATE_FIELDS and (d or not raw[k])) else "text"
    else:
        _, errs = check_record(stored, "mdy")
        if stored["grno"] and (dup := db.find_gr(stored["grno"], exclude_id=sid)):
            errs["grno"] = f"Same GR No. as {(dup['firstname'] or '').title()} {(dup['surname'] or '').title()}"
        vals, types = dict(stored), {}
        for k in DATE_FIELDS:
            d = parse_stored_date(stored[k])
            if d or not stored[k]:
                vals[k], types[k] = (d.isoformat() if d else ""), "date"
    return render_template("edit.html", r=r, vals=vals, types=types, errs=errs)


@app.route("/student/<int:sid>/print")
@need("local")
def print_record(sid):
    r = db.get(sid) or abort(404)
    audit("Record printed", f"GR {r['grno']} {(r['firstname'] or '').title()} {(r['surname'] or '').title()}")
    return render_template("print.html", r=r, now=_dt.datetime.now().strftime("%d/%m/%Y %H:%M"))


@app.route("/student/<int:sid>/delete", methods=["POST"])
@need("admin")
def delete(sid):
    r = db.get(sid) or abort(404)
    db.delete(sid)
    audit("Student deleted", "; ".join(f"{l}: {r[k]}" for k, l in FIELDS if r[k]), ref=sid,
          meta={"label": student_label(r)})
    flash(f"Deleted GR {r['grno']} – {r['firstname'].title()} {r['surname'].title()}")
    return redirect(url_for("search"))


# ---------------------------------------------------------------- smart import
IMPORT_JOBS = {}   # token -> uploaded file being checked (kept in memory for 12 hours)


def my_jobs():
    now = time.time()
    for t in [t for t, j in IMPORT_JOBS.items() if now - j["created"] > 12 * 3600]:
        IMPORT_JOBS.pop(t, None)
    return [(t, j) for t, j in IMPORT_JOBS.items()
            if j["user"] == g.user["username"] or g.user["role"] == "master"]


def get_job(tok):
    job = dict(my_jobs()).get(tok)
    if not job:
        flash("That import has expired or was closed. Please upload the file again.", "error")
        abort(redirect(url_for("import_page")))
    return job


def date_orders(job):
    data = job["grid"][job["header"] + 1:]
    out = {}
    for c, f in job["map"].items():
        if f in DATE_FIELDS:
            out[f] = job["date_fmt"] if job["date_fmt"] != "auto" else guess_date_order(
                [row[c] for row in data if c < len(row)])
    return out


def analyse(job):
    """Clean + check every row of the uploaded file."""
    data = job["grid"][job["header"] + 1:]
    orders = date_orders(job)
    existing = db.gr_index()
    seen, out = {}, []
    n = dict(ready=0, fix=0, dup=0, done=0, skipped=0, empty=0)
    for i, row in enumerate(data):
        excel_row = job["header"] + 2 + i
        if not any(to_text(c) for c in row):
            n["empty"] += 1
            continue
        if i in job["done"]:
            n["done"] += 1
            continue
        if i in job["skip"]:
            n["skipped"] += 1
            continue
        raw = {k: None for k in FIELD_KEYS}
        full = None
        for c, f in job["map"].items():
            if c < len(row) and f != "ignore":
                if f == "fullname":
                    full = row[c]
                else:
                    raw[f] = row[c]
        if full is not None:
            for k, v in split_full_name(full, job["name_order"]).items():
                if not to_text(raw[k]):
                    raw[k] = v
        row_orders = dict(orders)
        for k, v in job["over"].get(i, {}).items():
            raw[k] = v
            row_orders[k] = "dmy"
        rec, errs = check_record(raw, row_orders)
        dup = None
        gno = rec["grno"]
        if gno and "grno" not in errs:
            if gno in seen:
                errs["grno"] = f"Same GR No. as Excel row {seen[gno]} in this file"
            else:
                seen[gno] = excel_row
                dup = existing.get(gno)
        status = "fix" if errs else ("dup" if dup else "ready")
        n[status] += 1
        show = {k: (parse_stored_date(rec[k]).strftime("%d/%m/%Y") if k in DATE_FIELDS and rec[k] and k not in errs
                    else rec[k]) for k in FIELD_KEYS}
        out.append(dict(i=i, excel_row=excel_row, rec=rec, errs=errs, status=status, dup=dup, show=show))
    return out, n, orders


@app.route("/import", methods=["GET", "POST"])
@need("admin")
def import_page():
    if request.method == "POST":
        f = request.files.get("file")
        if not f or not f.filename:
            flash("Please choose a file.", "error")
            return redirect(url_for("import_page"))
        try:
            grid, sheet = read_grid(f.filename, f.read())
        except ImportError as ex:
            flash(f"Missing library '{ex.name}'. Install it with:  pip3 install {ex.name}", "error")
            return redirect(url_for("import_page"))
        except Exception as ex:
            flash(f"Could not read that file: {ex}", "error")
            return redirect(url_for("import_page"))
        if not grid:
            flash("That file is empty.", "error")
            return redirect(url_for("import_page"))
        header, mapping, name_order = detect_layout(grid, db.known_surnames())
        tok = secrets.token_urlsafe(8)
        IMPORT_JOBS[tok] = dict(user=g.user["username"], filename=os.path.basename(f.filename), sheet=sheet,
                                grid=grid, header=header, map=mapping, name_order=name_order, date_fmt="auto",
                                dup="skip", over={}, skip=set(), done=set(), created=time.time(),
                                created_txt=_dt.datetime.now().strftime("%d/%m %H:%M"))
        audit("Smart import started", f"{f.filename}: {len(grid) - header - 1:,} rows, sheet '{sheet}'")
        return redirect(url_for("import_review", tok=tok, map=1))
    return render_template("import.html", total=db.count(), jobs=my_jobs())


@app.route("/import/<tok>")
@need("admin")
def import_review(tok):
    job = get_job(tok)
    rows, n, orders = analyse(job)
    data = job["grid"][job["header"] + 1:]
    width = len(job["grid"][0])
    letters = lambda c: (letters(c // 26 - 1) if c >= 26 else "") + chr(65 + c % 26)
    cols = []
    for c in range(width):
        title = to_text(job["grid"][job["header"]][c]) if job["header"] >= 0 else ""
        samples = []
        for row in data:
            t = to_text(row[c])
            if t and t not in samples:
                samples.append(t[:30])
            if len(samples) == 3:
                break
        cols.append(dict(idx=c, title=f"{letters(c)}: {title}" if title else f"Column {letters(c)}",
                         samples=samples, field=job["map"].get(c, "ignore")))
    used = set(job["map"].values())
    have_names = "fullname" in used
    missing = [dict(FIELDS)[k] for k in REQUIRED if k not in used and not (have_names and k in NAME_FIELDS)]
    detected = sorted(set(orders.values()))
    detected_order = {("dmy",): "Day/Month/Year", ("mdy",): "Month/Day/Year"}.get(tuple(detected), "mixed" if detected else "no dates")
    return render_template("review.html", tok=tok, job=job, n=n, cols=cols, choices=MAP_CHOICES,
                           fix=[r for r in rows if r["status"] == "fix"][:100],
                           dups=[r for r in rows if r["status"] == "dup"],
                           ready=[r for r in rows if r["status"] == "ready"],
                           missing=missing, detected_order=detected_order,
                           show_map=request.args.get("map") or bool(missing))


@app.route("/import/<tok>/map", methods=["POST"])
@need("admin")
def import_map(tok):
    job = get_job(tok)
    f = request.form
    job["header"] = max(-1, min(int(f.get("header", job["header"])), len(job["grid"]) - 1))
    mapping = {}
    for c in range(len(job["grid"][0])):
        v = f.get(f"col{c}", "ignore")
        if v != "ignore" and v in dict(MAP_CHOICES):
            if v in mapping.values():
                flash(f"'{dict(MAP_CHOICES)[v]}' was chosen for two columns — only the first one is used.", "error")
                continue
            mapping[c] = v
    job["map"] = mapping
    job["name_order"] = f.get("name_order") if f.get("name_order") in ("sff", "ffs") else "sff"
    job["date_fmt"] = f.get("date_fmt") if f.get("date_fmt") in ("auto", "dmy", "mdy") else "auto"
    job["dup"] = "update" if f.get("dup") == "update" else "skip"
    flash("✓ Settings applied — every row was checked again.")
    return redirect(url_for("import_review", tok=tok))


@app.route("/import/<tok>/fix", methods=["POST"])
@need("admin")
def import_fix(tok):
    job = get_job(tok)
    fixed = skipped = 0
    for i in request.form.getlist("rows"):
        i = int(i)
        if request.form.get(f"skip{i}"):
            job["skip"].add(i)
            skipped += 1
        else:
            job["over"][i] = {k: request.form.get(f"f{i}_{k}", "") for k in FIELD_KEYS}
            fixed += 1
    rows, n, _ = analyse(job)
    flash(f"✓ Saved your fixes. {n['ready']} row{'s' if n['ready'] != 1 else ''} now ready"
          + (f", {n['fix']} still need fixing" if n["fix"] else "") + (f", {skipped} skipped" if skipped else "") + ".")
    return redirect(url_for("import_review", tok=tok))


@app.route("/import/<tok>/commit", methods=["POST"])
@need("admin")
def import_commit(tok):
    job = get_job(tok)
    rows, n, _ = analyse(job)
    ready = [r for r in rows if r["status"] == "ready"]
    upd = [r for r in rows if r["status"] == "dup"] if job["dup"] == "update" else []
    if not ready and not upd:
        flash("There are no perfect rows to import yet.", "error")
        return redirect(url_for("import_review", tok=tok))
    make_backup("before-import")
    ids = db.insert_many([r["rec"] for r in ready])
    for r in upd:
        db.update(r["dup"]["id"], r["rec"])
    job["done"] |= {r["i"] for r in ready + upd}
    left = n["fix"]
    audit("Smart import", f"{job['filename']}: {len(ready):,} added" + (f", {len(upd):,} updated" if upd else "")
          + (f", {left:,} still need fixing" if left else "") + (f", {n['dup']:,} existing GR skipped"
                                                                 if n["dup"] and not upd else ""),
          meta={"ids": ids + [r["dup"]["id"] for r in upd], "added": len(ready), "updated": len(upd),
                "file": job["filename"]})
    flash(f"✓ Imported {len(ready):,} student{'s' if len(ready) != 1 else ''}"
          + (f" and updated {len(upd):,}" if upd else "") + "."
          + (f" {left:,} row{'s' if left != 1 else ''} still need fixing below." if left else ""))
    if left:
        return redirect(url_for("import_review", tok=tok))
    IMPORT_JOBS.pop(tok, None)
    return redirect(url_for("import_page"))


@app.route("/import/<tok>/problems.csv")
@need("admin")
def import_problems_csv(tok):
    job = get_job(tok)
    rows, _, _ = analyse(job)
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["Excel row"] + FIELD_KEYS + ["Problems"])
    for r in rows:
        if r["status"] == "fix":
            w.writerow([r["excel_row"]] + [r["show"][k] for k in FIELD_KEYS]
                       + ["; ".join(f"{dict(FIELDS)[k]}: {e}" for k, e in r["errs"].items())])
    return Response("﻿" + buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=rows_to_fix.csv"})


@app.route("/import/<tok>/cancel", methods=["POST"])
@need("admin")
def import_cancel(tok):
    job = IMPORT_JOBS.pop(tok, None)
    if job:
        audit("Smart import closed", job["filename"])
    return redirect(url_for("import_page"))


# ---------------------------------------------------------------- data health
@app.route("/health")
@need("admin")
def health():
    total, problems, counts = health_scan()
    show = request.args.get("show", "")
    match = [p for p in problems if not show or show in p["errs"]]
    labels = dict(FIELDS, dupgr="Duplicate GR No.")
    return render_template("health.html", total=total, perfect=total - len(problems), bad=len(problems),
                           pct=round(100 * (total - len(problems)) / total, 1) if total else 100,
                           counts=sorted(counts.items(), key=lambda kv: -kv[1]), labels=labels, show=show,
                           rows=match[:300], shown=min(300, len(match)), matching=len(match))


@app.route("/export.csv")
@need("admin")
def export_csv():
    _, rows = db.search(request.args.get("q", ""), request.args.get("mode", "All"),
                        request.args.get("std", ""), limit=None)
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow([l for _, l in FIELDS])
    for r in rows:
        w.writerow([r[k] for k in FIELD_KEYS])
    q = request.args.get("q", "")
    audit("Export", f"{len(rows):,} students" + (f" (search: {q})" if q else " (all)"), meta={"count": len(rows)})
    return Response("﻿" + buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=smc_gr_export.csv"})


@app.route("/account", methods=["GET", "POST"])
@need("local")
def account():
    if request.method == "POST":
        me = g.user["username"]
        if not db.check_login(me, request.form["old"]):
            flash("Current password is wrong.", "error")
        elif len(request.form["new"]) < 6:
            flash("New password must be at least 6 characters.", "error")
        elif request.form["new"] != request.form["confirm"]:
            flash("New passwords do not match.", "error")
        else:
            db.set_password(me, request.form["new"])
            session["pv"] = db.user(me)["pwhash"][:16]
            audit("Password changed", "Own password")
            flash("✓ Password changed.")
    return render_template("account.html", email_levels=EMAIL_LEVELS,
                           has_photo=bool(db.blob(f"avatar:{g.user['username']}")))


@app.route("/account/photo", methods=["POST"])
@need("local")
def account_photo():
    key = f"avatar:{g.user['username']}"
    if request.form.get("remove"):
        db.del_blob(key)
        audit("Profile photo changed", "Photo removed")
        flash("✓ Profile photo removed.")
        return redirect(url_for("account"))
    up = request.files.get("photo")
    if not up or not up.filename:
        flash("Choose a photo first.", "error")
        return redirect(url_for("account"))
    try:
        mime, data = prepare_photo(up.read(), 512)
    except Bad as ex:
        flash(str(ex), "error")
        return redirect(url_for("account"))
    db.set_blob(key, mime, data)
    audit("Profile photo changed", "New photo")
    flash("✓ Profile photo updated.")
    return redirect(url_for("account"))


# ---------------------------------------------------------------- master: users
@app.route("/users")
@need("master")
def users():
    return render_template("users.html", users=db.users(), email_levels=EMAIL_LEVELS)


def save_email_for(name, email, level):
    email = (email or "").strip()
    if email and not EMAIL_RE.fullmatch(email):
        flash(f"'{email}' doesn't look like an email address.", "error")
        return False
    level = level if level in dict(EMAIL_LEVELS) else "warning"
    db.set_email(name, email or None, level)
    audit("Email address changed", f"{name}: {email or '(none)'} — {dict(EMAIL_LEVELS)[level]}")
    flash(f"✓ Email alerts for {name}: " + (f"{email} — {dict(EMAIL_LEVELS)[level].lower()}" if email else "no email address"))
    return True


@app.route("/users/<name>/email", methods=["POST"])
@need("master")
def user_email(name):
    if not db.user(name):
        abort(404)
    save_email_for(name, request.form.get("email"), request.form.get("email_level"))
    return redirect(url_for("users"))


@app.route("/account/email", methods=["POST"])
@need("local")
def account_email():
    save_email_for(g.user["username"], request.form.get("email"), request.form.get("email_level"))
    return redirect(url_for("account"))


@app.route("/users/add", methods=["POST"])
@need("master")
def user_add():
    name, pw, role = request.form["username"].strip(), request.form["password"], request.form["role"]
    if not re.fullmatch(r"[A-Za-z0-9._-]{3,30}", name):
        flash("Username must be 3–30 letters, numbers, dot, dash or underscore.", "error")
    elif db.user(name):
        flash(f"User '{name}' already exists.", "error")
    elif len(pw) < 6:
        flash("Password must be at least 6 characters.", "error")
    elif role not in ROLES:
        abort(400)
    else:
        db.add_user(name, pw, role)
        audit("User added", f"{name} ({ROLES[role]})", meta={"target": name})
        flash(f"✓ Added {ROLES[role]} user '{name}'.")
    return redirect(url_for("users"))


def _would_remove_last_master(target, new_role="local", new_active=False):
    u = db.user(target)
    masters = db.active_masters()
    still_master = new_role == "master" and new_active
    return u and u["username"] in masters and len(masters) == 1 and not still_master


@app.route("/users/<name>/update", methods=["POST"])
@need("master")
def user_update(name):
    role, active = request.form["role"], request.form.get("active") == "1"
    if role not in ROLES or not db.user(name):
        abort(400)
    if name == g.user["username"]:
        flash("You can't change your own access. Ask another Master user.", "error")
    elif _would_remove_last_master(name, role, active):
        flash("There must always be at least one active Master user.", "error")
    else:
        old = db.user(name)
        db.set_user(name, role, active)
        audit("User changed", f"{name}: {ROLES[old['role']]}{'' if old['active'] else ' (disabled)'} → "
              f"{ROLES[role]}{'' if active else ' (disabled)'}", meta={"target": name})
        flash(f"✓ '{name}' is now {ROLES[role]}{'' if active else ' (disabled)'}.")
    return redirect(url_for("users"))


@app.route("/users/<name>/password", methods=["POST"])
@need("master")
def user_password(name):
    if not db.user(name):
        abort(404)
    if len(request.form["password"]) < 6:
        flash("Password must be at least 6 characters.", "error")
    else:
        db.set_password(name, request.form["password"])
        audit("Password changed", f"Reset password for {name}", meta={"target": name})
        if name == g.user["username"]:
            session["pv"] = db.user(name)["pwhash"][:16]
        flash(f"✓ Password changed for '{name}'. They will need to log in again.")
    return redirect(url_for("users"))


@app.route("/users/<name>/delete", methods=["POST"])
@need("master")
def user_delete(name):
    if name == g.user["username"]:
        flash("You can't delete your own account.", "error")
    elif _would_remove_last_master(name):
        flash("There must always be at least one active Master user.", "error")
    elif db.user(name):
        old = db.user(name)
        db.delete_user(name)
        db.del_blob(f"avatar:{name}")
        audit("User deleted", f"{name} ({ROLES.get(old['role'], old['role'])})", meta={"target": name})
        flash(f"Deleted user '{name}'.")
    return redirect(url_for("users"))


# ---------------------------------------------------------------- master: settings
@app.route("/settings")
@need("master")
def settings():
    return render_template("settings.html", ip=lan_ip(), log=db.login_log(), presets=COLOR_PRESETS,
                           backups=list_backups()[:15], backup_dir=BACKUP_DIR, alert_kinds=ALERT_KINDS,
                           hist=db.settings_history(), themes=THEMES, login_layouts=LOGIN_LAYOUTS,
                           logs_choices=LOGS_CHOICES, has_login_pic=bool(db.blob("login_pic")),
                           dash_widgets=DASH_WIDGETS, login_arts=LOGIN_ARTS, pic_positions=PIC_POSITIONS, pic_effects=PIC_EFFECTS,
                           ui_styles=UI_STYLES, md_variants=ui.MD_VARIANTS, shapes=SHAPES, fonts=FONTS,
                           densities=DENSITIES, nav_styles=NAV_STYLES, swatches=ui.md3_swatches(g.S["color"]),
                           alert_cfg=alert_config(), audiences=AUDIENCES, has_smtp_pw=bool(db.smtp_password()),
                           default_url=app_base_url(), email_levels=EMAIL_LEVELS,
                           has_wipe_pw=bool(db.secret_setting("wipe_pw")), wipe_hold=wipe_hold_text(), student_count=db.count(),
                           wipe_open=wipe_unlocked(), wipe_open_min=wipe_open_minutes(),
                           email_users=[u for u in db.users() if u["email"] and u["active"]
                                        and (u["email_level"] or "warning") != "off"])


@app.route("/settings/email", methods=["POST"])
@need("master")
def settings_email():
    f = request.form
    try:
        port = int(f.get("smtp_port") or 0)
        assert 0 < port < 65536
    except (ValueError, AssertionError):
        flash("The email server port must be a number like 465 or 587.", "error")
        return redirect(url_for("settings") + "#email")
    for k in ("smtp_user", "smtp_from"):
        if f.get(k, "").strip() and not EMAIL_RE.fullmatch(f[k].strip()):
            flash(f"'{f[k]}' doesn't look like an email address.", "error")
            return redirect(url_for("settings") + "#email")
    app_url = f.get("app_url", "").strip().rstrip("/")
    if app_url and not re.fullmatch(r"https?://[^\s/]+(:\d+)?", app_url):
        flash("The link address should look like http://192.168.0.191:5050", "error")
        return redirect(url_for("settings") + "#email")
    vals = {"email_on": "1" if f.get("email_on") else "0", "smtp_host": f.get("smtp_host", "").strip(),
            "smtp_port": str(port), "smtp_security": f.get("smtp_security") if f.get("smtp_security") in ("ssl", "starttls", "none") else "ssl",
            "smtp_user": f.get("smtp_user", "").strip(), "smtp_from": f.get("smtp_from", "").strip(), "app_url": app_url}
    if f.get("smtp_password"):
        vals["smtp_password"] = f["smtp_password"].replace(" ", "")   # Gmail shows app passwords with spaces
    db.save_settings(vals)
    audit("Email settings changed", f"Email alerts {'on' if vals['email_on'] == '1' else 'off'}, server "
          f"{vals['smtp_host']}:{port} ({vals['smtp_security']}), account {vals['smtp_user']}"
          + ("; password changed" if f.get("smtp_password") else ""))
    if f.get("action") != "test":
        flash("✓ Email settings saved." + ("" if vals["email_on"] == "1" else " (Email alerts are switched off.)"))
        return redirect(url_for("settings") + "#email")
    to = f.get("test_to", "").strip()
    if not EMAIL_RE.fullmatch(to):
        flash("Type the email address to send the test to.", "error")
        return redirect(url_for("settings") + "#email")
    try:
        with smtp_connect() as s:
            s.send_message(build_email(to, g.user["username"], [dict(
                id=0, severity="warning", title="📧 Test email from the GR Finder",
                body="Email alerts are working. Real alerts will look like this.",
                ts=_dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), link="/notifications")],
                subject=f"[{g.S['school_name']}] Test email — GR Finder alerts work",
                intro="This is a test email sent from Settings → Email alerts."))
        db.save_settings({"email_status": f"{_dt.datetime.now():%d/%m %H:%M} — test email sent to {to}"})
        audit("Test email sent", to)
        flash(f"✓ Test email sent to {to}. Check the inbox (and the spam folder).")
    except Exception as ex:
        msg = friendly_email_error(ex)
        db.save_settings({"email_status": f"{_dt.datetime.now():%d/%m %H:%M} — test failed: {msg[:200]}"})
        flash("Test email failed: " + msg, "error")
    return redirect(url_for("settings") + "#email")


@app.route("/settings/alerts", methods=["POST"])
@need("master")
def settings_alerts():
    valid = {v for v, _ in AUDIENCES}
    cfg = {k: request.form.get(f"a_{k}") if request.form.get(f"a_{k}") in valid else d for k, _, d, _ in ALERT_KINDS}
    sens = request.form.get("ai_sensitivity") if request.form.get("ai_sensitivity") in ai.Z_LIMIT else "normal"
    old_cfg = alert_config()
    what = (f"Alerts: AI sensitivity {sens}, Mac notifications {'on' if request.form.get('notify_mac') else 'off'}"
            + "".join(f"; {k} → {v}" for k, v in cfg.items() if old_cfg.get(k) != v))
    db.change_settings({"alerts": json.dumps(cfg, sort_keys=True), "notify_mac": "1" if request.form.get("notify_mac") else "0",
                        "ai_sensitivity": sens}, g.user["username"], what)
    audit("Settings changed", what)
    flash("✓ Alert settings saved.")
    return redirect(url_for("settings") + "#alerts")


@app.route("/settings/test-alert", methods=["POST"])
@need("master")
def settings_test_alert():
    notify("test", "🔔 Test alert", f"This is a test alert from {g.user['username']}. If you can see this, "
           "alerts are working on your device.", url_for("notifications"), audience="all", severity="warning")
    flash("✓ Test alert sent to everyone. It pops up within 20 seconds on every signed-in device.")
    return redirect(url_for("settings") + "#alerts")


# ---------------------------------------------------------------- alerts pages
@app.route("/notifications")
@need("local")
def notifications():
    only_unread = not request.args.get("all")
    items = db.notifications_for(g.user["username"], LEVEL[g.user["role"]], only_unread=only_unread)
    now = _dt.datetime.now()
    views = [alert_view(n, now) for n in items]
    groups = []
    for v in views:
        if not groups or groups[-1][0] != v["group"]:
            groups.append((v["group"], []))
        groups[-1][1].append(v)
    counts = {k: sum(1 for v in views if v["sev"] == k) for k in SEV_LABEL}
    return render_template("notifications.html", groups=groups, total=len(views), counts=counts,
                           only_unread=only_unread, unread_n=sum(1 for v in views if not v["seen"]))


@app.route("/notifications/<int:nid>/read", methods=["POST"])
@need("local")
def notification_read(nid):
    me, lvl = g.user["username"], LEVEL[g.user["role"]]
    if any(n["id"] == nid for n in db.notifications_for(me, lvl, after=nid - 1, limit=5000)):
        db.mark_read(me, lvl, [nid])
    return jsonify(ok=True, unread=db.unread_count(me, lvl))


@app.route("/notifications/read", methods=["POST"])
@need("local")
def notifications_read():
    db.mark_read(g.user["username"], LEVEL[g.user["role"]])
    return redirect(url_for("notifications"))


@app.route("/notifications/<int:nid>")
@need("local")
def notification_open(nid):
    rows = [n for n in db.notifications_for(g.user["username"], LEVEL[g.user["role"]], after=nid - 1, limit=5000)
            if n["id"] == nid]
    if not rows:
        return redirect(url_for("notifications"))
    db.mark_read(g.user["username"], LEVEL[g.user["role"]], [nid])
    link = rows[0]["link"] or ""
    return redirect(link if link.startswith("/") and not link.startswith("//") else url_for("notifications"))


@app.route("/api/notifications")
@need("local")
def api_notifications():
    me, lvl = g.user["username"], LEVEL[g.user["role"]]
    after = request.args.get("after", "0")
    items = db.notifications_for(me, lvl, after=int(after) if after.isdigit() else 0, limit=20)
    return jsonify(unread=db.unread_count(me, lvl),
                   items=[dict(id=n["id"], title=LEADING_SYMBOLS.sub("", n["title"] or "").strip(), body=n["body"],
                               severity=n["severity"], seen=bool(n["seen"]),
                               label=ALERT_LOOK.get(n["kind"], ("bell", "Alert"))[1],
                               icon=str(ui.ic(ALERT_LOOK.get(n["kind"], ("bell",))[0], 18))) for n in items])


@app.route("/settings/brand", methods=["POST"])
@need("master")
def settings_brand():
    f = request.form
    color = f.get("color", "")
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
        flash("Please pick a valid colour.", "error")
        return redirect(url_for("settings"))
    vals = {"school_name": clean(f.get("school_name"))[:40] or "SMC School",
            "subtitle": clean(f.get("subtitle"))[:40], "color": color.lower()}
    up = request.files.get("logo")
    if f.get("remove_logo"):
        vals.update(logo="", logo_type="", logo_ver=str(int(time.time())))
    elif up and up.filename:
        data = up.read()
        kinds = {b"\x89PNG": "image/png", b"\xff\xd8": "image/jpeg", b"RIFF": "image/webp"}
        mime = next((m for sig, m in kinds.items() if data.startswith(sig)), None)
        if not mime and b"<svg" in data[:2000].lower():
            mime = "image/svg+xml"
        if not mime:
            flash("Logo must be a PNG, JPG, SVG or WebP image.", "error")
            return redirect(url_for("settings"))
        if len(data) > 2 * 1024 * 1024:
            flash("Logo is too big (max 2 MB).", "error")
            return redirect(url_for("settings"))
        vals.update(logo=base64.b64encode(data).decode(), logo_type=mime, logo_ver=str(int(time.time())))
    if f.get("theme") in dict((v, l) for v, l, _ in THEMES):
        vals["theme"] = f["theme"]
    what = (f"Look: name '{vals['school_name']}', subtitle '{vals['subtitle']}', colour {vals['color']}, "
            f"theme {vals.get('theme', g.S['theme'])}"
            + ("; logo removed" if f.get("remove_logo") else "; new logo" if "logo" in vals else ""))
    changed = db.change_settings(vals, g.user["username"], what)
    if changed:
        audit("Settings changed", what)
    flash("✓ Look updated." if changed else "Nothing changed.")
    return redirect(url_for("settings") + "#look")


@app.route("/settings/login", methods=["POST"])
@need("master")
def settings_login():
    f = request.form
    vals = {"login_layout": f.get("login_layout") if f.get("login_layout") in dict((v, l) for v, l, _ in LOGIN_LAYOUTS) else "split",
            "login_title": clean(f.get("login_title"))[:60] or "Welcome back",
            "login_text": clean(f.get("login_text"))[:160], "login_headline": clean(f.get("login_headline"))[:140],
            "login_caption": clean(f.get("login_caption"))[:80], "login_features": "1" if f.get("login_features") else "0",
            "login_art": f.get("login_art") if f.get("login_art") in [a[0] for a in LOGIN_ARTS] else "school",
            "login_pic_pos": f.get("login_pic_pos") if f.get("login_pic_pos") in dict(PIC_POSITIONS) else "center",
            "login_pic_fx": f.get("login_pic_fx") if f.get("login_pic_fx") in dict(PIC_EFFECTS) else "none"}
    try:
        vals["login_pic_shade"] = str(max(0, min(80, int(f.get("login_pic_shade", "45")))))
    except ValueError:
        vals["login_pic_shade"] = "45"
    up = request.files.get("picture")
    note = ""
    if f.get("remove_picture"):
        vals.update({"@login_pic": "", "login_pic_ver": str(int(time.time()))})
        note = "; picture removed"
    elif up and up.filename:
        data = up.read()
        if len(data) > 15 * 1024 * 1024:
            flash("That picture is too big (max 15 MB).", "error")
            return redirect(url_for("settings") + "#login")
        try:
            mime, data = prepare_photo(data, 2000)
        except Bad as ex:
            flash(str(ex), "error")
            return redirect(url_for("settings") + "#login")
        vals.update({"@login_pic": json.dumps([mime, base64.b64encode(data).decode()]),
                     "login_pic_ver": str(int(time.time()))})
        note = "; new picture"
    layout = dict((v, l) for v, l, _ in LOGIN_LAYOUTS)[vals["login_layout"]]
    what = f"Login page: {layout.lower()}, heading '{vals['login_title']}'{note}"
    changed = db.change_settings(vals, g.user["username"], what)
    if changed:
        audit("Settings changed", what)
    flash("✓ Login page updated — press Preview to see it." if changed else "Nothing changed.")
    return redirect(url_for("settings") + "#login")


@app.route("/settings/style", methods=["POST"])
@need("master")
def settings_style():
    f = request.form
    pick = lambda name, choices, default: f.get(name) if f.get(name) in [c[0] for c in choices] else default
    vals = {"ui_style": pick("ui_style", UI_STYLES, "md3"), "md_variant": pick("md_variant", ui.MD_VARIANTS, "tonal"),
            "shape": pick("shape", SHAPES, "medium"), "font": pick("font", FONTS, "auto"),
            "density": pick("density", DENSITIES, "comfortable"), "nav_style": pick("nav_style", NAV_STYLES, "drawer")}
    what = (f"Style: {dict((v, l) for v, l, _ in UI_STYLES)[vals['ui_style']]}, {vals['md_variant']} colours, "
            f"{vals['shape']} corners, font {vals['font']}, {vals['density']}, menu {vals['nav_style']}")
    changed = db.change_settings(vals, g.user["username"], what)
    if changed:
        audit("Settings changed", what)
    flash("✓ Style updated for everyone." if changed else "Nothing changed.")
    return redirect(url_for("settings") + "#style")


@app.route("/settings/access", methods=["POST"])
@need("master")
def settings_access():
    v = request.form.get("logs_access")
    if v not in LOGS_LEVEL:
        abort(400)
    label = dict((k, l) for k, l, _ in LOGS_CHOICES)[v]
    if db.change_settings({"logs_access": v}, g.user["username"], f"Logs & Live Monitor access: {label}"):
        audit("Settings changed", f"Logs & Live Monitor access: {label}")
    flash(f"✓ Logs & Live Monitor: {label}.")
    return redirect(url_for("settings") + "#access")


@app.route("/settings/dashboard", methods=["POST"])
@need("master")
def settings_dashboard():
    vals = {k: "1" if request.form.get(k) else "0" for k, _ in DASH_WIDGETS}
    vals["notice"] = clean(request.form.get("notice"))[:300]
    what = "Dashboard: " + ", ".join(f"{k[5:]} {'on' if v == '1' else 'off'}" for k, v in vals.items()
                                     if k.startswith("dash_")) + (f"; notice '{vals['notice']}'" if vals["notice"] else "; no notice")
    changed = db.change_settings(vals, g.user["username"], what)
    if changed:
        audit("Settings changed", what)
    flash("✓ Dashboard updated." if changed else "Nothing changed.")
    return redirect(url_for("settings") + "#dash")


def apply_runtime_settings():
    """Make running services follow the saved settings (after an undo, for example)."""
    try:
        keep_awake(db.settings().get("keep_awake") == "1")
    except Exception as ex:
        print("Keep-awake:", ex)


def revert_settings_to(hid, label):
    """Put settings back to how they were before history entry `hid`."""
    target = db.revert_target(hid)
    if not target:
        flash("Nothing to undo.", "error")
        return redirect(url_for("settings") + "#history")
    if "ip_allow" in target and not ip_allowed(request.remote_addr, parse_ip_rules(target["ip_allow"])[0]):
        flash(f"Not undone — the old allowed-devices list would block your own device ({request.remote_addr}).", "error")
        return redirect(url_for("settings") + "#history")
    before = db.settings()
    changed = db.change_settings(target, g.user["username"], label)
    if not changed:
        flash("The settings are already like that — nothing to change.")
        return redirect(url_for("settings") + "#history")
    names = ", ".join(dict.fromkeys(SETTING_LABELS.get(k, k) for k in changed if k not in HIDDEN_KEYS))
    audit("Settings changed", f"{label} ({names})")
    apply_runtime_settings()
    after = db.settings()
    if after["lan_access"] != before["lan_access"] or after["port"] != before["port"]:
        host = request.host.rsplit(":", 1)[0]
        on_laptop = request.remote_addr in ("127.0.0.1", "::1")
        restart_soon()
        return render_template("restarting.html", port=after["port"],
                               new_url=f"http://{host}:{after['port']}/settings" if (after["lan_access"] == "1" or on_laptop) else "")
    flash(f"✓ Undone: {names}. (This can be undone too.)")
    return redirect(url_for("settings"))


@app.route("/settings/undo", methods=["POST"])
@need("master")
def settings_undo():
    hid = db.latest_history_id()
    if not hid:
        flash("Nothing to undo.", "error")
        return redirect(url_for("settings"))
    return revert_settings_to(hid, f"Undo: {db.history_entry(hid)['what']}"[:300])


@app.route("/settings/revert/<int:hid>", methods=["POST"])
@need("master")
def settings_revert(hid):
    h = db.history_entry(hid)
    if not h:
        abort(404)
    return revert_settings_to(hid, f"Went back to before: {h['what']}"[:300])


BACKUP_DIR = os.path.join(os.path.dirname(os.path.abspath(DB_PATH)), "backups")
BACKUP_KEEP = 40


def make_backup(reason="manual"):
    """Copy the whole database into backups/ (safe while the app is running)."""
    os.makedirs(BACKUP_DIR, exist_ok=True)
    name = f"smc_gr_{_dt.datetime.now():%Y-%m-%d_%H%M%S}_{reason}.db"
    dest = sqlite3.connect(os.path.join(BACKUP_DIR, name))
    with db.lock:
        db.conn.backup(dest)
    dest.close()
    files = sorted(f for f in os.listdir(BACKUP_DIR) if f.startswith("smc_gr_") and f.endswith(".db"))
    for old in files[:-BACKUP_KEEP]:
        os.remove(os.path.join(BACKUP_DIR, old))
    return name


BACKUP_KINDS = {"daily": ("Daily", ""), "manual": ("Manual", "admin"), "before-import": ("Before import", "warnb"),
                "before-cleanup": ("Before AI clean-up", "warnb"), "before-restore": ("Before restore", "warnb"),
                "uploaded": ("Uploaded file", "okb")}


def list_backups():
    if not os.path.isdir(BACKUP_DIR):
        return []
    out = []
    for f in sorted(os.listdir(BACKUP_DIR), reverse=True):
        if f.startswith("smc_gr_") and f.endswith(".db"):
            p = os.path.join(BACKUP_DIR, f)
            m = re.match(r"smc_gr_(\d{4})-(\d\d)-(\d\d)_(\d\d)(\d\d)\d\d_(.+)\.db$", f)
            label, cls = BACKUP_KINDS.get(m.group(6) if m else "", ((m.group(6) if m else "Backup").replace("-", " ").capitalize(), ""))
            when = (f"{m.group(3)}/{m.group(2)}/{m.group(1)} {m.group(4)}:{m.group(5)}" if m else
                    _dt.datetime.fromtimestamp(os.path.getmtime(p)).strftime("%d/%m/%Y %H:%M"))
            out.append(dict(name=f, size=f"{os.path.getsize(p) / 1048576:.1f} MB", when=when, label=label, cls=cls))
    return out


def daily_backup_loop():
    while True:
        try:
            today = _dt.date.today().isoformat()
            if db.settings().get("backup_daily", "1") == "1" and not any(
                    b["name"].startswith(f"smc_gr_{today}") and "daily" in b["name"] for b in list_backups()):
                make_backup("daily")
        except Exception as ex:          # never let a backup problem stop the app
            print("Backup failed:", ex)
        time.sleep(3600)


# ---------------------------------------------------------------- restore from a backup file
def inspect_backup(path):
    """What's inside a backup file — or Bad if it isn't a usable GR Finder backup."""
    with open(path, "rb") as fh:
        if fh.read(16) != b"SQLite format 3\x00":
            raise Bad("That file is not a GR Finder backup (it should be a .db file from the backups folder).")
    c = sqlite3.connect(path, timeout=10)
    c.row_factory = sqlite3.Row
    try:
        tables = {r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if "students" not in tables:
            raise Bad("That file has no student records — it isn't a GR Finder backup.")
        if c.execute("PRAGMA quick_check").fetchone()[0] != "ok":
            raise Bad("That backup file is damaged and can't be restored.")
        cols = {r[1] for r in c.execute("PRAGMA table_info(students)")}
        if not {"grno", "surname", "firstname"} <= cols:
            raise Bad("That file's student table doesn't look like the GR Finder's.")
        users = []
        if "users" in tables:
            ucols = {r[1] for r in c.execute("PRAGMA table_info(users)")}
            users = [r[0] + (f" ({ROLES.get(r[1], r[1])})" if r[1] else "") for r in c.execute(
                "SELECT username, " + ("role" if "role" in ucols else "''") + " FROM users ORDER BY username")]
        school = ""
        if "settings" in tables:
            r = c.execute("SELECT value FROM settings WHERE key='school_name'").fetchone()
            school = r[0] if r else ""
        newest = c.execute("SELECT MAX(created_at) FROM students").fetchone()[0] if "created_at" in cols else None
        return dict(students=c.execute("SELECT COUNT(*) FROM students").fetchone()[0], users=users,
                    school=school, newest=newest)
    except sqlite3.DatabaseError as ex:
        raise Bad(f"That file can't be read as a backup ({ex}).")
    finally:
        c.close()


def restore_from(path, scope):
    """Replace students (and, for scope 'all', users + settings) with the backup's. Logs & alerts are kept."""
    keep = ("secret", "port", "lan_access", "ip_allow", "wipe_pw", "wipe_state", "wipe_hold_until")           # never lock anyone out / change the address
    with db.lock:
        c = db.conn
        c.commit()
        c.execute("ATTACH DATABASE ? AS bk", (path,))
        try:
            def copy(table, where=""):
                mine = [r[1] for r in c.execute(f"PRAGMA main.table_info({table})")]
                theirs = {r[1] for r in c.execute(f"PRAGMA bk.table_info({table})")}
                cols = ",".join(f'"{k}"' for k in mine if k in theirs)
                c.execute(f"DELETE FROM main.{table}" + (f" WHERE {where}" if where else ""))
                c.execute(f"INSERT OR REPLACE INTO main.{table} ({cols}) SELECT {cols} FROM bk.{table}"
                          + (f" WHERE {where}" if where else ""))
            copy("students")
            if scope == "all":
                tables = {r[0] for r in c.execute("SELECT name FROM bk.sqlite_master WHERE type='table'")}
                if "users" in tables:
                    copy("users")
                    if not c.execute("SELECT 1 FROM main.users WHERE role='master' AND active=1").fetchone():
                        raise Bad("That backup has no active Master user, so users can't be restored from it.")
                if "settings" in tables:
                    copy("settings", "key NOT IN (" + ",".join(f"'{k}'" for k in keep) + ")")
                if "blobs" in tables:
                    copy("blobs")
            c.commit()
        except Exception:
            c.rollback()
            raise
        finally:
            c.execute("DETACH DATABASE bk")
        db.version += 1


# ================================================================ wipe all data (with 30-minute recovery)
WIPE_WINDOW = 30 * 60                                     # seconds the Recover Data button stays available
WIPE_TABLES = ("students", "activity", "notifications", "notif_reads")
WIPE_FILE = os.path.join(os.path.dirname(os.path.abspath(DB_PATH)), ".wipe_holding.db")
WIPE_FAILS = {}                                           # username -> times of wrong wipe passwords
WIPE_LOCK = threading.Lock()


def wipe_state():
    try:
        st = json.loads(db.secret_setting("wipe_state") or "{}")
    except ValueError:
        st = {}
    return st if st.get("expires") else {}


def wipe_view():
    st = wipe_state()
    left = int(st["expires"] - time.time()) if st else 0
    if left <= 0:
        return None
    at, until = _dt.datetime.fromtimestamp(st["at"]), _dt.datetime.fromtimestamp(st["expires"])
    counts = st.get("counts", {})
    return dict(left=left, by=st.get("by", ""), at_txt=f"{at:%H:%M}", until_txt=f"{until:%H:%M}",
                students=counts.get("students", 0), logs=counts.get("activity", 0),
                alerts=counts.get("notifications", 0))


def wipe_hold_text():
    """After a forgotten wipe password is reset, wiping stays locked for 24 hours."""
    try:
        until = float(db.secret_setting("wipe_hold_until") or 0)
    except ValueError:
        until = 0
    return _dt.datetime.fromtimestamp(until).strftime("%d %b %Y, %H:%M") if until > time.time() else ""


def _shred(path):
    """Overwrite a file with zeros, then delete it."""
    for p in (path, path + "-journal", path + "-wal", path + "-shm"):
        if os.path.exists(p):
            try:
                n = os.path.getsize(p)
                with open(p, "r+b") as fh:
                    fh.write(b"\0" * n)
                    fh.flush()
                    os.fsync(fh.fileno())
            except OSError:
                pass
            try:
                os.remove(p)
            except OSError:
                pass


def wipe_password_ok(password):
    raw = db.secret_setting("wipe_pw")
    if not raw or ":" not in raw or not password:
        return False
    salt, h = raw.split(":", 1)
    return secrets.compare_digest(hash_password(password, salt)[1], h)


WIPE_OPEN_SECS = 10 * 60                                  # how long the Wipe data section stays open


def wipe_unlocked():
    """The Wipe data section opens only after the wipe password is entered (for 10 minutes, this browser only)."""
    if not db.secret_setting("wipe_pw"):
        return True                           # nothing to protect yet: first set-up of the wipe password
    return (session.get("wipe_open_user") == g.user["username"]
            and session.get("wipe_open_until", 0) > time.time())


def wipe_open_minutes():
    return max(1, round((session.get("wipe_open_until", 0) - time.time()) / 60)) if wipe_unlocked() else 0


def wipe_too_many(username):
    now = time.time()
    fails = [t for t in WIPE_FAILS.get(username, []) if now - t < 900]
    WIPE_FAILS[username] = fails
    return len(fails) >= 5


def wipe_failed(username, what):
    now = time.time()
    fails = WIPE_FAILS.setdefault(username, [])
    fails.append(now)
    n = len([t for t in fails if now - t < 900])
    audit("Wipe password wrong", f"{what} ({n} of 5)")
    if n >= 3:
        notify("data_wipe", "Wrong wipe passwords", f"{n} wrong wipe passwords for {username} in 15 minutes.",
               severity="critical", link=url_for("logs"), dkey=f"wipe-fail-{username}-{int(now // 900)}")


def is_master_password(password):
    return any(u["role"] == "master" and secrets.compare_digest(hash_password(password, u["salt"])[1], u["pwhash"])
               for u in db.users())


def wipe_all(username):
    """Move all student records, logs and alerts into a temporary holding copy, then clear them."""
    with WIPE_LOCK, db.lock:
        if wipe_state():
            raise Bad("A wipe is already waiting — recover it or wait until it is final.")
        c = db.conn
        c.commit()
        counts = {t: c.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in WIPE_TABLES}
        _shred(WIPE_FILE)
        tmp = WIPE_FILE + ".tmp"
        _shred(tmp)
        dest = sqlite3.connect(tmp)
        c.backup(dest)
        dest.close()
        check = sqlite3.connect(tmp)
        try:
            ok = check.execute("PRAGMA integrity_check").fetchone()[0] == "ok" and all(
                check.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] == n for t, n in counts.items())
        finally:
            check.close()
        if not ok:
            _shred(tmp)
            raise Bad("The temporary copy could not be checked, so nothing was wiped.")
        os.replace(tmp, WIPE_FILE)
        now = time.time()
        st = {"at": now, "expires": now + WIPE_WINDOW, "by": username, "counts": counts}
        try:
            for t in WIPE_TABLES:
                c.execute(f"DELETE FROM {t}")
            c.execute("INSERT OR REPLACE INTO settings VALUES ('wipe_state', ?)", (json.dumps(st),))
            c.commit()
        except Exception:
            c.rollback()
            _shred(WIPE_FILE)
            raise
        db.version += 1
    return counts


def wipe_recover():
    """Put every wiped table back exactly as it was at the moment of the wipe."""
    with WIPE_LOCK, db.lock:
        st = wipe_state()
        if not st or time.time() > st["expires"]:
            raise Bad("The 30-minute recovery time has ended — the wiped data was deleted for good.")
        if not os.path.exists(WIPE_FILE):
            raise Bad("The temporary copy of the wiped data is missing, so it can't be recovered.")
        c = db.conn
        c.commit()
        c.execute("ATTACH DATABASE ? AS wh", (WIPE_FILE,))
        try:
            for t in WIPE_TABLES:
                mine = [r[1] for r in c.execute(f"PRAGMA main.table_info({t})")]
                theirs = {r[1] for r in c.execute(f"PRAGMA wh.table_info({t})")}
                cols = ",".join(f'"{k}"' for k in mine if k in theirs)
                c.execute(f"DELETE FROM main.{t}")
                c.execute(f"INSERT INTO main.{t} ({cols}) SELECT {cols} FROM wh.{t}")
            marks = ",".join("?" * len(WIPE_TABLES))
            seqs = c.execute(f"SELECT name, seq FROM wh.sqlite_sequence WHERE name IN ({marks})", WIPE_TABLES).fetchall()
            c.execute(f"DELETE FROM main.sqlite_sequence WHERE name IN ({marks})", WIPE_TABLES)
            c.executemany("INSERT INTO main.sqlite_sequence (name, seq) VALUES (?, ?)", [tuple(r) for r in seqs])
            c.execute("DELETE FROM settings WHERE key='wipe_state'")
            c.commit()
        except Exception:
            c.rollback()
            raise
        finally:
            c.execute("DETACH DATABASE wh")
        db.version += 1
    _shred(WIPE_FILE)
    return st


def wipe_finalize():
    """The 30 minutes are over: destroy the holding copy and squeeze the deleted rows out of the database file."""
    with WIPE_LOCK:
        st = wipe_state()
        with db.lock:
            db.conn.execute("DELETE FROM settings WHERE key='wipe_state'")
            db.conn.commit()
        _shred(WIPE_FILE)
        try:
            with db.lock:
                db.conn.execute("VACUUM")
                db.conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        except sqlite3.Error as ex:
            print("VACUUM after wipe:", ex)
    if st:
        when = _dt.datetime.fromtimestamp(st["at"]).strftime("%d/%m/%Y %H:%M")
        record_event("system", "", "127.0.0.1", "Wipe made final",
                     f"Data wiped by {st.get('by', '?')} at {when} was deleted for good (30 minutes passed)")
        notify("data_wipe", "Wiped data deleted for good",
               f"The 30-minute recovery time for the wipe at {when} has ended. The data can no longer be recovered.",
               severity="warning", dkey=f"wipe-final-{int(st['at'])}")


def wipe_check():
    """Called on requests and by the watcher: finish a wipe whose 30 minutes are over."""
    st = wipe_state()
    if st and time.time() >= st["expires"]:
        wipe_finalize()
    elif not st and os.path.exists(WIPE_FILE):
        _shred(WIPE_FILE)                     # leftover copy with no wipe waiting


def wipe_watch_loop():
    while True:
        try:
            wipe_check()
        except Exception as ex:               # never stop watching
            print("Wipe watcher:", ex)
        time.sleep(10)


@app.route("/settings/wipe-password", methods=["POST"])
@need("master")
def wipe_password():
    f = request.form
    me = g.user
    has = bool(db.secret_setting("wipe_pw"))
    forgot = has and f.get("forgot") == "1"
    new, new2 = f.get("new", ""), f.get("new2", "")
    err = None
    if has and not forgot and not wipe_unlocked():
        flash("Open the Wipe data section with the wipe password first.", "error")
        return redirect(url_for("settings") + "#danger")
    if not db.check_login(me["username"], f.get("master_password", "")):
        err = "Your normal Master password is not correct."
    elif has and not forgot and not wipe_password_ok(f.get("old", "")):
        err = "The current wipe password is not correct. If you forgot it, tick “I forgot the wipe password”."
    elif len(new) < 8:
        err = "The wipe password must be at least 8 characters."
    elif new != new2:
        err = "The two new wipe passwords are not the same."
    elif is_master_password(new):
        err = "The wipe password must be different from the Master login password."
    if err:
        audit("Wipe password not changed", err)
        flash(err, "error")
        return redirect(url_for("settings") + "#danger")
    salt, h = hash_password(new)
    vals = {"wipe_pw": f"{salt}:{h}"}
    if forgot:
        vals["wipe_hold_until"] = str(time.time() + 24 * 3600)
    db.save_settings(vals)
    what = "reset (forgotten)" if forgot else ("changed" if has else "set")
    audit("Wipe password " + what.split()[0], "Wipe password " + what)
    if forgot:
        notify("data_wipe", "Wipe password was reset",
               f"{me['username']} reset the forgotten wipe password. Wiping is locked for 24 hours.", link=url_for("settings") + "#danger")
        flash("Wipe password reset. For safety, Wipe All Data is locked for the next 24 hours.")
    else:
        flash("Wipe password " + ("changed." if has else "saved. Keep it somewhere safe — it is different from your login password."))
    return redirect(url_for("settings") + "#danger")


@app.route("/settings/wipe-open", methods=["POST"])
@need("master")
def wipe_open():
    me = g.user
    if wipe_too_many(me["username"]):
        flash("Too many wrong wipe passwords. Try again in 15 minutes.", "error")
    elif wipe_password_ok(request.form.get("password", "")):
        WIPE_FAILS.pop(me["username"], None)
        session["wipe_open_user"] = me["username"]
        session["wipe_open_until"] = time.time() + WIPE_OPEN_SECS
        audit("Wipe data opened", "Wipe data section unlocked for 10 minutes")
    else:
        wipe_failed(me["username"], "Wrong password to open Wipe data")
        flash("Wrong wipe password. The Wipe data section stays locked.", "error")
    return redirect(url_for("settings") + "#danger")


@app.route("/settings/wipe-lock", methods=["POST"])
@need("master")
def wipe_lock():
    session.pop("wipe_open_user", None)
    session.pop("wipe_open_until", None)
    flash("Wipe data section locked.")
    return redirect(url_for("settings") + "#danger")


@app.route("/data/wipe", methods=["POST"])
@need("master")
def wipe_all_data():
    me = g.user
    back = redirect(url_for("settings") + "#danger")
    if not db.secret_setting("wipe_pw"):
        flash("Set a separate wipe password first.", "error")
        return back
    if wipe_hold_text():
        flash(f"Wipe All Data is locked until {wipe_hold_text()} because the wipe password was reset.", "error")
        return back
    if not wipe_unlocked():
        flash("The Wipe data section is locked. Enter the wipe password to open it first.", "error")
        return back
    if wipe_view():
        flash("A wipe is already waiting — use Recover Data or wait until it is final.", "error")
        return back
    now = time.time()
    fails = [t for t in WIPE_FAILS.get(me["username"], []) if now - t < 900]
    if len(fails) >= 5:
        flash("Too many wrong wipe passwords. Try again in 15 minutes.", "error")
        return back
    if request.form.get("username", "") != me["username"] or not wipe_password_ok(request.form.get("wipe_password", "")):
        fails.append(now)
        WIPE_FAILS[me["username"]] = fails
        audit("Wipe password wrong", f"Second sign-in for Wipe All Data failed ({len(fails)} of 5)")
        if len(fails) >= 3:
            notify("data_wipe", "Wrong wipe passwords",
                   f"{len(fails)} wrong wipe passwords for {me['username']} in 15 minutes.", severity="critical",
                   link=url_for("logs"), dkey=f"wipe-fail-{me['username']}-{int(now // 900)}")
        flash("Second sign-in failed: the wipe password is not correct. Nothing was wiped.", "error")
        return back
    if request.form.get("understand") != "1":
        flash("Tick the box to confirm you understand what will be removed.", "error")
        return back
    WIPE_FAILS.pop(me["username"], None)
    try:
        counts = wipe_all(me["username"])
    except Bad as ex:
        flash(str(ex), "error")
        return back
    audit("All data wiped", f"{counts['students']} students, {counts['activity']} log entries and "
                            f"{counts['notifications']} alerts removed. Recoverable for 30 minutes.", meta=counts)
    notify("data_wipe", "All data wiped",
           f"{me['username']} wiped {counts['students']} student records, the activity log and alerts. "
           "The Master can recover everything within 30 minutes.", severity="critical", link=url_for("dashboard"))
    flash(f"All data wiped: {counts['students']:,} students, {counts['activity']:,} log entries and "
          f"{counts['notifications']:,} alerts. Press Recover Data within 30 minutes to put everything back.")
    return redirect(url_for("dashboard"))


@app.route("/data/recover", methods=["POST"])
@need("master")
def wipe_recover_data():
    try:
        st = wipe_recover()
    except Bad as ex:
        flash(str(ex), "error")
        return redirect(url_for("dashboard"))
    c = st.get("counts", {})
    when = _dt.datetime.fromtimestamp(st["at"]).strftime("%H:%M")
    audit("Wiped data recovered", f"Everything wiped at {when} by {st.get('by', '?')} was put back: "
                                  f"{c.get('students', 0)} students, {c.get('activity', 0)} log entries, "
                                  f"{c.get('notifications', 0)} alerts", meta=c)
    notify("data_wipe", "Wiped data recovered",
           f"{g.user['username']} recovered all data wiped at {when} ({c.get('students', 0)} students).",
           severity="warning", link=url_for("dashboard"))
    flash(f"Recovered: all {c.get('students', 0):,} students, logs and alerts are back exactly as they were.")
    return redirect(url_for("dashboard"))


def backup_path(name):
    if not re.fullmatch(r"smc_gr_[\w-]+\.db", name or "") or not os.path.exists(os.path.join(BACKUP_DIR, name)):
        abort(404)
    return os.path.join(BACKUP_DIR, name)


@app.route("/settings/restore/upload", methods=["POST"])
@need("master")
def restore_upload():
    up = request.files.get("file")
    if not up or not up.filename:
        flash("Choose a backup file first.", "error")
        return redirect(url_for("settings") + "#backups")
    os.makedirs(BACKUP_DIR, exist_ok=True)
    name = f"smc_gr_{_dt.datetime.now():%Y-%m-%d_%H%M%S}_uploaded.db"
    path = os.path.join(BACKUP_DIR, name)
    up.save(path)
    try:
        inspect_backup(path)
    except Bad as ex:
        os.remove(path)
        flash(str(ex), "error")
        return redirect(url_for("settings") + "#backups")
    audit("Backup uploaded", f"{up.filename} → {name}")
    return redirect(url_for("restore_check", name=name))


@app.route("/settings/restore/<name>", methods=["GET", "POST"])
@need("master")
def restore_check(name):
    path = backup_path(name)
    try:
        info = inspect_backup(path)
    except Bad as ex:
        flash(str(ex), "error")
        return redirect(url_for("settings") + "#backups")
    b = next((x for x in list_backups() if x["name"] == name), {})
    info.update(label=b.get("label", "Backup"), when=b.get("when", ""))
    if request.method == "GET":
        return render_template("restore.html", name=name, info=info, now_students=db.count())
    scope = "all" if request.form.get("scope") == "all" and info["users"] else "students"
    safety = make_backup("before-restore")
    before = db.count()
    try:
        restore_from(path, scope)
    except Bad as ex:
        flash(str(ex), "error")
        return redirect(url_for("restore_check", name=name))
    what = (f"{'Students, users and settings' if scope == 'all' else 'Student records'} restored from "
            f"{info['label'].lower()} backup {name} ({before:,} → {db.count():,} students). Safety copy: {safety}")
    audit("Backup restored", what)
    notify("restore", "♻️ A backup was restored", f"{g.user['username']}: {what}", url_for("settings") + "#backups",
           dkey=f"restore:{safety}")
    flash(Markup(f"✓ Restored — now {db.count():,} students. Changed your mind? "
                 f"<a href=\"{url_for('restore_check', name=safety)}\">Undo this restore</a>"))
    return redirect(url_for("settings") + "#backups")


@app.route("/settings/backup", methods=["POST"])
@need("master")
def settings_backup():
    name = make_backup("manual")
    audit("Backup made", name)
    flash(f"✓ Backup saved: {name}")
    return redirect(url_for("settings") + "#backups")


@app.route("/backups/<name>")
@need("master")
def download_backup(name):
    if not re.fullmatch(r"smc_gr_[\w-]+\.db", name) or not os.path.exists(os.path.join(BACKUP_DIR, name)):
        abort(404)
    audit("Backup downloaded", name)
    with open(os.path.join(BACKUP_DIR, name), "rb") as fh:
        return Response(fh.read(), mimetype="application/octet-stream",
                        headers={"Content-Disposition": f"attachment; filename={name}"})


def restart_soon():
    """Restart this program in the same window, after the current response is sent."""
    args = [a for a in sys.argv if a != "--no-browser"] + ["--no-browser"]
    threading.Timer(1.0, lambda: os.execv(sys.executable, [sys.executable] + args)).start()


# ---------------------------------------------------------------- services (Mac helpers)
AGENT = "com.smcschool.grfinder"
AGENT_PLIST = os.path.expanduser(f"~/Library/LaunchAgents/{AGENT}.plist")
DESKTOP_APP = os.path.expanduser("~/Desktop/SMC GR Finder.app")
STATE_DIR = os.path.expanduser("~/Library/Application Support/SMC GR Finder")
START_COMMAND = os.path.join(BASE_DIR, "Start SMC GR Finder.command")


def _run(*cmd, timeout=20):
    try:
        return subprocess.run(list(cmd), capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return None


def keep_awake_running():
    r = _run("pgrep", "-f", f"caffeinate -i -s -w {os.getpid()}")
    return bool(r and r.returncode == 0 and r.stdout.strip())


def keep_awake(on):
    """Stop this Mac from going to sleep while the app runs (the screen can still turn off)."""
    if sys.platform != "darwin":
        return
    if on and not keep_awake_running():
        subprocess.Popen(["caffeinate", "-i", "-s", "-w", str(os.getpid())],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    elif not on:
        _run("pkill", "-f", f"caffeinate -i -s -w {os.getpid()}")


def autostart_state():
    """True / False = start-at-login on / off; None = not set up on this computer."""
    if sys.platform != "darwin" or not os.path.exists(AGENT_PLIST):
        return None
    r = _run("launchctl", "print-disabled", f"gui/{os.getuid()}")
    m = re.search(rf'"{re.escape(AGENT)}"\s*=>\s*(\w+)', r.stdout if r else "")
    return not (m and m.group(1) in ("disabled", "true"))


def set_autostart(on):
    if sys.platform != "darwin":
        raise Bad("Start-at-login is only available on a Mac.")
    if on and not os.path.exists(AGENT_PLIST):
        os.makedirs(os.path.dirname(AGENT_PLIST), exist_ok=True)
        with open(AGENT_PLIST, "w") as fh:
            fh.write(f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>{AGENT}</string>
    <key>ProgramArguments</key>
    <array>
        <string>/usr/bin/open</string>
        <string>-a</string>
        <string>Terminal</string>
        <string>{mescape(START_COMMAND)}</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
</dict>
</plist>
""")
    _run("launchctl", "enable" if on else "disable", f"gui/{os.getuid()}/{AGENT}")


def write_state_file():
    """Lets the Desktop button find the app's port without opening the Desktop folder."""
    if os.environ.get("SMC_DB"):           # a test copy — leave the real app's details alone
        return
    try:
        os.makedirs(STATE_DIR, exist_ok=True)
        with open(os.path.join(STATE_DIR, "port"), "w") as fh:
            fh.write(str(db.settings()["port"]))
        with open(os.path.join(STATE_DIR, "folder"), "w") as fh:
            fh.write(BASE_DIR)
    except OSError:
        pass


DESKTOP_SCRIPT = r'''-- SMC GR Finder · Desktop button: start, open, restart or stop all services
on run
	set appDir to "__DIR__"
	set p to "5050"
	try
		set p to do shell script "cat \"$HOME/Library/Application Support/SMC GR Finder/port\""
	end try
	set u to "http://127.0.0.1:" & p
	if my isUp(u) then
		set choice to button returned of (display dialog "SMC GR Finder is running." & return & return & "On this Mac: " & u buttons {"Stop", "Restart", "Open"} default button "Open" with title "SMC GR Finder" with icon note)
		if choice is "Open" then
			open location u
		else if choice is "Restart" then
			do shell script "/usr/sbin/lsof -ti tcp:" & p & " -sTCP:LISTEN | xargs kill -HUP"
			delay 2
			if my waitUp(u, 40) then
				open location u
			else
				do shell script "open -a Terminal " & quoted form of (appDir & "/Start SMC GR Finder.command")
			end if
		else
			do shell script "/usr/sbin/lsof -ti tcp:" & p & " -sTCP:LISTEN | xargs kill -TERM"
			display notification "All GR Finder services are stopped." with title "SMC GR Finder"
		end if
	else
		do shell script "open -a Terminal " & quoted form of (appDir & "/Start SMC GR Finder.command")
		if my waitUp(u, 45) then
			open location u
		else
			display dialog "SMC GR Finder didn't start. Look at the Terminal window for the reason." buttons {"OK"} default button "OK" with title "SMC GR Finder" with icon caution
		end if
	end if
end run

on isUp(u)
	try
		return (do shell script "curl -s -o /dev/null -w '%{http_code}' --max-time 2 " & u & "/login") is "200"
	on error
		return false
	end try
end isUp

on waitUp(u, secs)
	repeat secs times
		if my isUp(u) then return true
		delay 1
	end repeat
	return false
end waitUp
'''


def _icon_png(path, size, c1, c2):
    """Draw the Desktop button's icon (gradient tile + magnifier) as a PNG — no extra libraries needed."""
    s = size / 1024.0
    (r1, g1, b1), (r2, g2, b2) = ui._rgb(c1), ui._rgb(c2)
    cx = cy = 512 * s
    half, rad = 412 * s, 185 * s
    lens_c, lens_r, lens_w = (468 * s, 462 * s), 178 * s, 30 * s
    h0, h1, hw = (600 * s, 594 * s), (722 * s, 716 * s), 40 * s
    bars = [((382 * s, 418 * s), (554 * s, 418 * s)), ((382 * s, 470 * s), (520 * s, 470 * s)), ((382 * s, 522 * s), (480 * s, 522 * s))]

    def seg(px, py, a, b):
        ax, ay = a
        bx, by = b
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
        return ((px - ax - t * dx) ** 2 + (py - ay - t * dy) ** 2) ** 0.5

    def box(px, py, off=0.0):
        qx, qy = abs(px - cx) - (half - rad), abs(py - cy - off) - (half - rad)
        return (max(qx, 0) ** 2 + max(qy, 0) ** 2) ** 0.5 + min(max(qx, qy), 0) - rad

    rows = []
    for y in range(size):
        row = bytearray(b"\x00")
        py = y + 0.5
        for x in range(size):
            px = x + 0.5
            d = box(px, py)
            a_body = max(0.0, min(1.0, 0.5 - d))
            sh = 0.0
            if a_body < 1:
                ds = box(px, py, 14 * s)
                sh = 0.32 * max(0.0, min(1.0, 1 - max(ds, 0) / (34 * s))) ** 2
            if a_body <= 0:
                row += bytes((0, 0, 0, int(sh * 255)))
                continue
            t = (px + py) / (2 * size)
            r, gg, b = r1 + (r2 - r1) * t, g1 + (g2 - g1) * t, b1 + (b2 - b1) * t
            hl = 0.10 * max(0.0, 1 - py / (size * 0.6))
            r, gg, b = r + (255 - r) * hl, gg + (255 - gg) * hl, b + (255 - b) * hl
            dl = abs(((px - lens_c[0]) ** 2 + (py - lens_c[1]) ** 2) ** 0.5 - lens_r) - lens_w
            dh = seg(px, py, h0, h1) - hw
            db_ = min(seg(px, py, a, bb) - 13 * s for a, bb in bars)
            w = max(0.0, min(1.0, 0.5 - min(dl, dh)))
            w = max(w, 0.92 * max(0.0, min(1.0, 0.5 - db_)))
            r, gg, b = r + (255 - r) * w, gg + (255 - gg) * w, b + (255 - b) * w
            alpha = a_body + sh * (1 - a_body)
            row += bytes((int(r), int(gg), int(b), int(alpha * 255)))
        rows.append(bytes(row))
    raw = b"".join(rows)

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    with open(path, "wb") as fh:
        fh.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
                 + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def create_desktop_button():
    """Make 'SMC GR Finder.app' on the Desktop: double-click to start / open / restart / stop."""
    if sys.platform != "darwin":
        raise Bad("The Desktop button is for Mac. On Windows use 'Start SMC GR Finder (Windows).bat'.")
    write_state_file()
    tmp = tempfile.mkdtemp(prefix="smc_btn_")
    try:
        src = os.path.join(tmp, "button.applescript")
        with open(src, "w") as fh:
            fh.write(DESKTOP_SCRIPT.replace("__DIR__", BASE_DIR.replace("\\", "\\\\").replace('"', '\\"')))
        app_path = os.path.join(tmp, "SMC GR Finder.app")
        r = _run("osacompile", "-o", app_path, src, timeout=60)
        if not r or r.returncode != 0:
            raise Bad("Couldn't build the Desktop button: " + ((r.stderr or "").strip() if r else "osacompile missing"))
        try:   # custom icon in the school colour
            S = db.settings()
            iconset = os.path.join(tmp, "icon.iconset")
            os.makedirs(iconset)
            big = os.path.join(iconset, "icon_512x512@2x.png")
            _icon_png(big, 1024, S["color"], ui.theme_colors(S["color"])["p3"])
            for n in (16, 32, 128, 256, 512):
                for scale in (1, 2):
                    px = n * scale
                    name = f"icon_{n}x{n}{'@2x' if scale == 2 else ''}.png"
                    if px != 1024:
                        _run("sips", "-z", str(px), str(px), big, "--out", os.path.join(iconset, name))
            res = os.path.join(app_path, "Contents", "Resources")
            r = _run("iconutil", "-c", "icns", iconset, "-o", os.path.join(res, "applet.icns"))
            if r and r.returncode == 0:
                car = os.path.join(res, "Assets.car")
                if os.path.exists(car):
                    os.remove(car)
                _run("plutil", "-remove", "CFBundleIconName", os.path.join(app_path, "Contents", "Info.plist"))
                _run("codesign", "--force", "--deep", "-s", "-", app_path, timeout=60)
        except Exception as ex:
            print("Desktop button icon:", ex)
        if os.path.exists(DESKTOP_APP):
            shutil.rmtree(DESKTOP_APP)
        shutil.move(app_path, DESKTOP_APP)
        os.utime(DESKTOP_APP)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def uptime_txt():
    up = int(time.time() - STARTED)
    return (f"{up // 86400}d {up % 86400 // 3600}h {up % 3600 // 60}m" if up >= 86400
            else f"{up // 3600}h {up % 3600 // 60}m" if up >= 3600 else f"{up // 60}m {up % 60}s")


def services_status():
    S = db.settings()
    backups = list_backups()
    auto, awake = autostart_state(), keep_awake_running()
    mac = sys.platform == "darwin"
    lan = S["lan_access"] == "1"
    email_ok = S["email_on"] == "1" and S["smtp_host"] and "failed" not in (S["email_status"] or "") \
        and "problem" not in (S["email_status"] or "")
    out = [
        dict(key="server", icon="cpu", name="Web app", toggle=False, on=True, led="on", state="Running",
             help=f"Up for {uptime_txt()} and served {STATS['requests']:,} requests. Everything below depends on it.",
             actions=[]),
        dict(key="lan", icon="wifi", name="Wi-Fi access", toggle=True, on=lan, led="on" if lan else "",
             state="Phones & PCs can connect" if lan else "Only this laptop",
             help=(f"Others open http://{lan_ip()}:{S['port']}" if lan else "Turn on to use the app from phones and other computers on the school Wi-Fi.")
             + " Switching this restarts the app for a few seconds.",
             confirm="This restarts the app for a few seconds. Continue?", actions=[("#", "Allowed devices", "sliders")]),
        dict(key="ai", icon="sparkles", name="Alerts & AI watchdog", toggle=True, on=S["ai_watch_on"] == "1",
             led="on" if S["ai_watch_on"] == "1" else "", state="Watching every change" if S["ai_watch_on"] == "1" else "Off — no automatic alerts",
             help="Learns from the register and the activity log, and raises alerts for anything unusual: double edits, odd entries, wrong passwords, new devices…",
             actions=[]),
        dict(key="mac", icon="bell", name="Mac notifications", toggle=mac, on=S["notify_mac"] == "1",
             led="on" if S["notify_mac"] == "1" else "", state="Pop-ups with sound on this Mac" if S["notify_mac"] == "1" else "Off",
             help="Warnings also pop up on this laptop's screen, even when the browser is closed.", actions=[]),
        dict(key="email", icon="mail", name="Email alerts", toggle=True, on=S["email_on"] == "1",
             led=("on" if email_ok else "warn") if S["email_on"] == "1" else "",
             state=("On" if S["email_on"] == "1" else "Off") + (f" · {S['email_status'][:60]}" if S["email_status"] else ""),
             help="Sends alerts to people's inboxes. Needs the school email account set up in Settings.",
             actions=[], link=True),
        dict(key="backup", icon="database", name="Daily backups", toggle=True, on=S["backup_daily"] == "1",
             led="on" if S["backup_daily"] == "1" else "warn",
             state=(f"Last: {backups[0]['when']}" if backups else "No backups yet") + ("" if S["backup_daily"] == "1" else " · daily backups off"),
             help="A full copy of students, users and settings every day (newest 40 kept). Restore any of them from Settings.",
             actions=[("settings_backup", "Back up now", "save")]),
        dict(key="usb", icon="usb", name="USB backup", toggle=True, on=S.get("usb_on") == "1",
             led=("on" if any(v.get("ok") for v in _usb_state().values()) else "warn") if S.get("usb_on") == "1" else "",
             state=usb_next_text(S), help="Copies a backup onto the school's USB stick or external hard disk automatically.",
             actions=[("/usb", "USB Backup page", "usb")]),
        dict(key="awake", icon="coffee", name="Keep this Mac awake", toggle=mac, on=awake, led="on" if awake else "",
             state="Mac won't fall asleep" if awake else "Mac may sleep when idle",
             help="Stops the laptop going to sleep while the app runs, so phones can always connect. The screen can still turn off. (Closing the lid still sleeps it.)",
             actions=[]),
        dict(key="autostart", icon="play", name="Start when the Mac starts", toggle=mac, on=bool(auto),
             led="on" if auto else "", state="Starts by itself at login" if auto else ("Off" if auto is False else "Not set up"),
             help="Opens the GR Finder automatically every time you log in to this Mac.", actions=[]),
        dict(key="desktop", icon="monitor", name="Desktop button", toggle=False, on=os.path.exists(DESKTOP_APP),
             led="on" if os.path.exists(DESKTOP_APP) else "", state="On your Desktop" if os.path.exists(DESKTOP_APP) else "Not created yet",
             help="A 'SMC GR Finder' icon on the Desktop to start, open, restart or stop all services with a double-click.",
             actions=[("services_desktop", "Re-create button" if os.path.exists(DESKTOP_APP) else "Create button", "plus")] if mac else []),
    ]
    for s in out:
        if s["key"] == "lan":
            s["actions"] = [(url_for("settings") + "#network", "Allowed devices", "sliders")]
        if s["key"] == "email":
            s["actions"] = [(url_for("settings") + "#email", "Email setup", "mail")]
    return out


@app.route("/services")
@need("master")
def services():
    sv = services_status()
    counted = [s for s in sv if s["key"] not in ("email",)]   # email needs its own setup, so it isn't counted
    return render_template("services.html", services=sv, n_on=sum(1 for s in counted if s["on"]),
                           n_total=len(counted), uptime=uptime_txt(), ip=lan_ip())


SERVICE_KEYS = {"usb": "usb_on", "ai": "ai_watch_on", "mac": "notify_mac", "email": "email_on", "backup": "backup_daily",
                "awake": "keep_awake", "lan": "lan_access"}
SERVICE_NAMES = {"ai": "Alerts & AI watchdog", "mac": "Mac notifications", "email": "Email alerts",
                 "backup": "Daily backups", "awake": "Keep this Mac awake", "lan": "Wi-Fi access",
                 "autostart": "Start when the Mac starts", "usb": "USB backup"}


@app.route("/services/<name>", methods=["POST"])
@need("master")
def services_set(name):
    on = request.form.get("on") == "1"
    if name not in SERVICE_NAMES:
        abort(404)
    label = f"{SERVICE_NAMES[name]} turned {'on' if on else 'off'}"
    try:
        if name == "autostart":
            set_autostart(on)
        else:
            before = db.settings()
            db.change_settings({SERVICE_KEYS[name]: "1" if on else "0"}, g.user["username"], f"Services: {label}")
            if name == "awake":
                keep_awake(on)
            if name == "lan" and before["lan_access"] != ("1" if on else "0"):
                audit("Service changed", label)
                restart_soon()
                host = request.host.rsplit(":", 1)[0]
                new_url = f"http://{host}:{before['port']}/services" if (on or request.remote_addr in ("127.0.0.1", "::1")) else ""
                return render_template("restarting.html", new_url=new_url, port=before["port"])
    except Bad as ex:
        flash(str(ex), "error")
        return redirect(url_for("services"))
    audit("Service changed", label)
    flash(f"✓ {label}.")
    return redirect(url_for("services") + f"#svc-{name}")


@app.route("/services/all", methods=["POST"])
@need("master")
def services_all():
    S = db.settings()
    db.change_settings({"ai_watch_on": "1", "notify_mac": "1", "backup_daily": "1", "keep_awake": "1"},
                       g.user["username"], "Services: turned on all services")
    keep_awake(True)
    msgs = []
    if sys.platform == "darwin":
        try:
            if not autostart_state():
                set_autostart(True)
            if not os.path.exists(DESKTOP_APP):
                create_desktop_button()
                msgs.append("Desktop button created")
        except Exception as ex:
            msgs.append(f"couldn't finish: {ex}")
    audit("Service changed", "Turned on all services" + (f" ({'; '.join(msgs)})" if msgs else ""))
    if S["lan_access"] != "1":
        db.change_settings({"lan_access": "1"}, g.user["username"], "Services: Wi-Fi access turned on")
        restart_soon()
        return render_template("restarting.html", new_url=f"http://{request.host.rsplit(':', 1)[0]}:{S['port']}/services",
                               port=S["port"])
    flash("✓ All services are on" + (" — " + "; ".join(msgs) if msgs else "") + ".")
    return redirect(url_for("services"))


@app.route("/services/desktop", methods=["POST"])
@need("master")
def services_desktop():
    try:
        create_desktop_button()
    except Exception as ex:
        flash(f"Couldn't create the Desktop button: {ex}", "error")
        return redirect(url_for("services"))
    audit("Service changed", "Desktop button created")
    flash("✓ 'SMC GR Finder' button is on your Desktop. Double-click it any time to start, open, restart or stop the app.")
    return redirect(url_for("services") + "#svc-desktop")


@app.route("/services/stop", methods=["POST"])
@need("master")
def services_stop():
    audit("App stopped", "Stopped from the Services page")
    threading.Timer(1.0, lambda: os.kill(os.getpid(), signal.SIGTERM)).start()
    return render_template("stopped.html")


@app.route("/settings/network", methods=["POST"])
@need("master")
def settings_network():
    S = g.S
    rules, bad = parse_ip_rules(request.form.get("ip_allow", ""))
    try:
        port = int(request.form.get("port", "5050"))
        assert 1024 <= port <= 65535
    except (ValueError, AssertionError):
        flash("Port must be a number between 1024 and 65535.", "error")
        return redirect(url_for("settings"))
    if bad:
        flash("Not saved — these are not valid IP addresses: " + ", ".join(bad), "error")
        return redirect(url_for("settings"))
    if not ip_allowed(request.remote_addr, rules):
        flash(f"Not saved — that list would block your own device ({request.remote_addr}).", "error")
        return redirect(url_for("settings"))
    lan = "1" if request.form.get("lan_access") else "0"
    vals = {"ip_allow": "\n".join(rules), "lan_access": lan, "port": str(port)}
    what = (f"Network: other devices {'allowed' if lan == '1' else 'blocked'}, port {port}, "
            f"allowed IPs: {', '.join(rules) or 'any'}")
    if db.change_settings(vals, g.user["username"], what):
        audit("Settings changed", what)
    if lan != S["lan_access"] or str(port) != S["port"]:
        host = request.host.rsplit(":", 1)[0]
        on_laptop = request.remote_addr in ("127.0.0.1", "::1")
        new_url = f"http://{host}:{port}/settings" if (lan == "1" or on_laptop) else ""
        restart_soon()
        return render_template("restarting.html", new_url=new_url, port=port)
    flash("✓ Network settings saved.")
    return redirect(url_for("settings"))


@app.route("/settings/restart", methods=["POST"])
@need("master")
def settings_restart():
    audit("App restarted")
    restart_soon()
    return render_template("restarting.html", new_url=url_for("settings", _external=True), port=g.S["port"])


# ---------------------------------------------------------------- USB / external drive backup
USB = {"lock": threading.Lock(), "running": None, "last": None, "seen": None, "drives": [], "progress": ""}
USB_NAME = re.compile(r"^GR-Finder_(\d{4}-\d\d-\d\d)_(\d\d)(\d\d)(?:_[\w-]+)?\.(db|zip|dmg)$")
USB_WHEN = [("both", "Plugged in + daily", "As soon as the drive is plugged in, and every day at the time below while it stays plugged in"),
            ("plug", "When plugged in", "Each time the drive is plugged in (not more often than the gap below)"),
            ("daily", "Daily at a set time", "Once a day at the time below, if the drive is plugged in then"),
            ("manual", "Only when I click", "No automatic copies — use the Back up now button")]
USB_WHAT = [("full", "Data + program", "Students, users, settings, logs AND the program and setup guides — rebuild the app on a new computer from the drive alone"),
            ("data", "Data only", "Just the database: students, users, settings, logs. Smaller and faster")]
USB_KEEP = [("smart", "Smart history", "Last 14 days, then one a week for 3 months, then one a month for 2 years"),
            ("last", "Last few", "Keep only the newest backups (how many: below)"),
            ("all", "Keep everything", "Never delete — you are warned when the drive is nearly full")]


def _usb_state():
    try:
        return json.loads(db.settings().get("usb_state") or "{}")
    except ValueError:
        return {}


def _usb_approved():
    try:
        return {d["id"]: d for d in json.loads(db.settings().get("usb_drives") or "[]")}
    except ValueError:
        return {}


def list_drives():
    """External / USB drives this computer can write to right now."""
    out = []
    if sys.platform == "darwin":
        try:
            names = sorted(os.listdir("/Volumes"))
        except OSError:
            names = []
        for name in names:
            path = os.path.join("/Volumes", name)
            if not os.path.ismount(path) or os.path.realpath(path) == "/":
                continue
            r = _run("diskutil", "info", "-plist", path, timeout=10)
            try:
                info = plistlib.loads(r.stdout.encode()) if r and r.returncode == 0 else {}
            except Exception:
                info = {}
            if info.get("Internal", True) and not info.get("RemovableMedia") and not info.get("Ejectable"):
                continue                      # this Mac's own disks
            out.append(dict(id=info.get("VolumeUUID") or info.get("DiskUUID") or f"{name}-{info.get('TotalSize', 0)}",
                            name=info.get("VolumeName") or name, path=path,
                            fs=info.get("FilesystemUserVisibleName") or info.get("FilesystemName") or "",
                            readonly=not info.get("WritableVolume", True) or not os.access(path, os.W_OK)))
    elif os.name == "nt":
        import ctypes
        import string
        system = (os.environ.get("SystemDrive") or "C:")[0].upper()
        for letter in string.ascii_uppercase:
            root = f"{letter}:\\"
            if letter == system or ctypes.windll.kernel32.GetDriveTypeW(root) not in (2, 3) or not os.path.exists(root):
                continue
            label, serial, fs = ctypes.create_unicode_buffer(261), ctypes.c_uint32(), ctypes.create_unicode_buffer(64)
            ctypes.windll.kernel32.GetVolumeInformationW(root, label, 261, ctypes.byref(serial), None, None, fs, 64)
            out.append(dict(id=f"{serial.value:08X}", name=label.value or f"Drive {letter}", path=root, fs=fs.value))
    else:
        user = os.environ.get("USER", "")
        seen = set()
        for base in (f"/media/{user}", f"/run/media/{user}", "/media"):
            if not os.path.isdir(base):
                continue
            for name in sorted(os.listdir(base)):
                path = os.path.join(base, name)
                if path in seen or not os.path.ismount(path):
                    continue
                seen.add(path)
                st = os.statvfs(path)
                out.append(dict(id=f"{name}-{st.f_blocks * st.f_frsize}", name=name, path=path, fs="",
                                readonly=not os.access(path, os.W_OK)))
    state, ok = _usb_state(), _usb_approved()
    for d in out:
        d.setdefault("readonly", False)
        try:
            u = shutil.disk_usage(d["path"])
            d.update(total=u.total, free=u.free)
        except OSError:
            d.update(total=0, free=0)
        d["approved"] = d["id"] in ok
        d["last"] = state.get(d["id"], {})
    return out


def _gb(n):
    return f"{n / 1e9:.1f} GB" if n >= 1e9 else f"{n / 1e6:.0f} MB"


def _usb_snapshot(dest):
    """A consistent single-file copy of the live database."""
    out = sqlite3.connect(dest)
    with db.lock:
        db.conn.backup(out)
    out.execute("PRAGMA journal_mode=DELETE")
    out.close()


def _usb_prune(folder, keep, n_keep):
    files = []
    for f in os.listdir(folder):
        m = USB_NAME.match(f)
        if m:
            try:
                files.append((_dt.datetime.strptime(f"{m.group(1)} {m.group(2)}{m.group(3)}", "%Y-%m-%d %H%M"), f))
            except ValueError:
                pass
    files.sort(reverse=True)
    drop = []
    if keep == "last":
        drop = [f for _, f in files[max(1, n_keep):]]
    elif keep == "smart":
        now, kept = _dt.datetime.now(), set()
        for t, f in files:
            age = (now - t).days
            if age <= 14:
                continue
            key = ("w", t.isocalendar()[:2]) if age <= 92 else ("m", (t.year, t.month)) if age <= 730 else None
            if key is None or key in kept:
                drop.append(f)
            else:
                kept.add(key)
    for f in drop:
        for x in (f, "._" + f):          # "._" = hidden helper file macOS adds on USB drives
            try:
                os.remove(os.path.join(folder, x))
            except OSError:
                pass
    return len(drop)


USB_README = """SMC School GR-Number Finder — backups
=====================================
Each file here is a complete backup made automatically by the GR Finder.

GR-Finder_<date>_<time>.db   database only (students, users, settings, logs)
GR-Finder_<date>_<time>.zip  database + the program + setup guides
GR-Finder_<date>_<time>.dmg  password-protected backup (Mac disk image) — needs the backup password

To restore: in the GR Finder go to USB Backup → plug in this drive → Show backups → Restore.
To rebuild on a new computer: unzip the newest .zip, rename the .db inside to smc_gr_data.db,
keep it next to smc_gr_finder.py and follow the setup guide for Windows, Mac or Linux.

Keep this drive somewhere safe — it contains student records.
"""


def run_usb_backup(drive, reason="manual", who="system"):
    """Copy one backup onto a drive. Returns a result dict; never raises."""
    if not USB["lock"].acquire(blocking=False):
        return dict(ok=False, msg="Another USB backup is already running.")
    S = db.settings()
    t0, now = time.time(), _dt.datetime.now()
    res = dict(ok=False, drive=drive["name"], id=drive["id"], when=now.strftime("%Y-%m-%d %H:%M"), reason=reason)
    USB["running"] = dict(drive=drive["name"], since=t0)
    tmp = tempfile.mkdtemp(prefix="smc_usb_")
    try:
        full, enc = S.get("usb_what", "full") == "full", S.get("usb_encrypt") == "1"
        pw = db.secret_setting("usb_password") if enc else ""
        if enc and (sys.platform != "darwin" or not pw):
            raise Bad("Password protection is on but no backup password is set (or this isn't a Mac).")
        folder = os.path.join(drive["path"], (S.get("usb_folder") or "SMC GR Finder Backups").strip() or "SMC GR Finder Backups")
        os.makedirs(folder, exist_ok=True)
        stage = os.path.join(tmp, "SMC GR Finder Backup")
        os.makedirs(stage)
        USB["progress"] = "Copying the database…"
        _usb_snapshot(os.path.join(stage, "smc_gr_data.db"))
        if full:
            USB["progress"] = "Adding the program…"
            for f in ("smc_gr_finder.py", "smc_ai.py", "smc_ui.py", "requirements.txt",
                      "Start SMC GR Finder.command", "Start SMC GR Finder (Windows).bat"):
                if os.path.exists(os.path.join(BASE_DIR, f)):
                    shutil.copy2(os.path.join(BASE_DIR, f), stage)
            for d in ("data", "Setup Guides"):
                if os.path.isdir(os.path.join(BASE_DIR, d)):
                    shutil.copytree(os.path.join(BASE_DIR, d), os.path.join(stage, d))
            with open(os.path.join(stage, "README.txt"), "w") as fh:
                fh.write(USB_README)
        base = f"GR-Finder_{now:%Y-%m-%d_%H%M}"
        if enc:
            USB["progress"] = "Locking it with the password…"
            art = os.path.join(tmp, base + ".dmg")
            r = subprocess.run(["hdiutil", "create", "-volname", f"GR Finder backup {now:%Y-%m-%d %H%M}", "-srcfolder", stage,
                                "-encryption", "AES-256", "-stdinpass", "-format", "UDZO", "-fs", "HFS+", art],
                               input=pw.encode(), capture_output=True, timeout=600)
            if r.returncode != 0:
                raise Bad("Couldn't create the password-protected backup: " + r.stderr.decode(errors="replace").strip()[:200])
        elif full:
            USB["progress"] = "Packing…"
            art = os.path.join(tmp, base + ".zip")
            with zipfile.ZipFile(art, "w", zipfile.ZIP_DEFLATED) as z:
                for root, _dirs, files in os.walk(stage):
                    for f in files:
                        p = os.path.join(root, f)
                        z.write(p, os.path.relpath(p, tmp))
        else:
            art = os.path.join(tmp, base + ".db")
            shutil.move(os.path.join(stage, "smc_gr_data.db"), art)
        size = os.path.getsize(art)
        free = shutil.disk_usage(drive["path"]).free
        if free < size * 1.2 + 20e6:
            raise Bad(f"The drive is full — {_gb(free)} free, the backup needs {_gb(size)}. Delete old files or use a bigger drive.")
        USB["progress"] = f"Writing {_gb(size)} to {drive['name']}…"
        name = os.path.basename(art)
        dest, part = os.path.join(folder, name), os.path.join(folder, name + ".part")
        with open(art, "rb") as src, open(part, "wb") as out:
            shutil.copyfileobj(src, out, 1024 * 1024)
            out.flush()
            os.fsync(out.fileno())
        os.replace(part, dest)
        with open(os.path.join(folder, "README.txt"), "w") as fh:
            fh.write(USB_README)
        if S.get("usb_verify", "1") == "1":
            USB["progress"] = "Checking the copy…"
            _usb_verify(dest, tmp, pw)
            res["verified"] = True
        try:
            n_keep = max(1, int(S.get("usb_keep_n") or 30))
        except ValueError:
            n_keep = 30
        res["pruned"] = _usb_prune(folder, S.get("usb_keep", "smart"), n_keep)
        free_after = shutil.disk_usage(drive["path"]).free
        res.update(ok=True, file=name, size=_gb(size), secs=round(time.time() - t0, 1), free=_gb(free_after),
                   low=free_after < max(size * 3, 0.1 * (drive.get("total") or 0)))
        res["msg"] = (f"{name} ({_gb(size)}) saved to {drive['name']} in {res['secs']} s"
                      + (", checked OK" if res.get("verified") else "") + (f", {res['pruned']} old removed" if res["pruned"] else ""))
    except Exception as ex:   # noqa: BLE001 — a backup problem must never stop the app
        res["msg"] = str(ex) if isinstance(ex, Bad) else f"{type(ex).__name__}: {ex}"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        USB["running"], USB["progress"] = None, ""
        USB["last"] = res
        state = _usb_state()
        st = state.get(drive["id"], {})
        st.update(name=drive["name"], tried=res["when"], ok=res["ok"], msg=res["msg"][:300])
        if res["ok"]:
            st.update(last=res["when"], file=res.get("file"), size=res.get("size"))
        state[drive["id"]] = st
        db.save_settings({"usb_state": json.dumps(state)})
        db.log(who, "", "", "USB backup" if res["ok"] else "USB backup failed", f"{drive['name']}: {res['msg']}"[:900])
        USB["lock"].release()
    if S.get("usb_alerts", "1") == "1":
        if res["ok"]:
            notify("usb_backup", "💾 USB backup done", res["msg"] + (" — the drive is nearly full." if res.get("low") else ""),
                   "/usb", severity="warning" if res.get("low") else "info", dkey=f"usbok:{drive['id']}:{res['when']}")
        else:
            notify("usb_backup", "💾 USB backup failed", f"{drive['name']}: {res['msg']}", "/usb", severity="critical",
                   dkey=f"usbfail:{drive['id']}:{res['when']}")
    if res["ok"] and S.get("usb_eject") == "1":
        res["ejected"] = eject_drive(drive)
    return res


def _usb_verify(path, tmp, pw=""):
    """Re-open the copy on the drive to make sure it isn't damaged."""
    if path.endswith(".db"):
        c = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        try:
            if c.execute("PRAGMA quick_check").fetchone()[0] != "ok":
                raise Bad("The copy on the drive is damaged (check failed). Try another drive.")
        finally:
            c.close()
    elif path.endswith(".zip"):
        with zipfile.ZipFile(path) as z:
            if z.testzip() is not None:
                raise Bad("The zip on the drive is damaged (check failed). Try another drive.")
            inner = next((n for n in z.namelist() if n.endswith("smc_gr_data.db")), None)
            if not inner:
                raise Bad("The zip on the drive has no database inside.")
            z.extract(inner, os.path.join(tmp, "verify"))
            _usb_verify(os.path.join(tmp, "verify", inner), tmp)
    elif path.endswith(".dmg"):
        try:
            r = subprocess.run(["hdiutil", "verify", "-stdinpass", path], input=pw.encode(), capture_output=True, timeout=600)
        except (OSError, subprocess.SubprocessError):
            r = None
        if not r or r.returncode != 0:
            raise Bad("The password-protected backup on the drive failed its check. Try another drive.")


def eject_drive(drive):
    if sys.platform == "darwin":
        r = _run("diskutil", "eject", drive["path"], timeout=60)
    elif os.name == "nt":
        return False
    else:
        r = _run("gio", "mount", "-e", drive["path"], timeout=60) or _run("umount", drive["path"], timeout=60)
    return bool(r and r.returncode == 0)


def usb_next_text(S=None):
    S = S or db.settings()
    if S.get("usb_on") != "1":
        return "Automatic USB backup is off"
    w, tm = S.get("usb_when", "both"), S.get("usb_time", "18:00")
    return {"both": f"When a drive is plugged in, and daily at {tm}", "plug": "Each time a drive is plugged in",
            "daily": f"Daily at {tm} if a drive is plugged in", "manual": "Only when you press Back up now"}.get(w, "")


def usb_watch_loop():
    """Looks for drives every 15 seconds and backs up when it's time."""
    while True:
        usb_tick()
        time.sleep(15)


def usb_tick():
    """One look at the drives: back up if a drive was just plugged in or the daily time has come."""
    try:
        S = db.settings()
        drives = list_drives()
        USB["drives"] = drives
        prev = USB["seen"] if USB["seen"] is not None else set()
        USB["seen"] = {d["id"] for d in drives}
        if S.get("usb_on") == "1" and not USB["running"]:
            when = S.get("usb_when", "both")
            now = _dt.datetime.now()
            try:
                hh, mm = (int(x) for x in (S.get("usb_time") or "18:00").split(":"))
                due_today = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
            except ValueError:
                due_today = now.replace(hour=18, minute=0, second=0, microsecond=0)
            try:
                gap = max(0.0, float(S.get("usb_gap") or 6))
            except ValueError:
                gap = 6.0
            for d in drives:
                if d["readonly"]:
                    continue
                if S.get("usb_only_approved", "1") == "1" and not d["approved"]:
                    if d["id"] not in prev:
                        notify("usb_backup", "💾 Unknown drive plugged in",
                               f"'{d['name']}' isn't an approved backup drive, so nothing was copied to it. "
                               "To use it, approve it on the USB Backup page.", "/usb", severity="info", dkey=f"usbnew:{d['id']}")
                    continue
                st = d["last"]
                try:
                    last = _dt.datetime.strptime(st.get("tried") or st.get("last") or "", "%Y-%m-%d %H:%M")
                except ValueError:
                    last = None
                plugged = d["id"] not in prev and when in ("plug", "both") and (last is None or (now - last).total_seconds() >= gap * 3600)
                daily = when in ("daily", "both") and now >= due_today and (last is None or last < due_today)
                if plugged or daily:
                    run_usb_backup(d, "plugged in" if plugged else "daily")
                    break                     # one at a time; others next round
        if S.get("usb_on") == "1" and S.get("usb_alerts", "1") == "1" and time.time() - USB.get("overdue", 0) > 6 * 3600:
            USB["overdue"] = time.time()
            lasts = [v.get("last") for v in _usb_state().values() if v.get("last")]
            newest = max(lasts) if lasts else None
            if newest is None or (_dt.datetime.now() - _dt.datetime.strptime(newest, "%Y-%m-%d %H:%M")).days >= 7:
                notify("usb_backup", "💾 No USB backup for 7 days",
                       ("The last USB backup was on " + newest if newest else "There has never been a USB backup")
                       + ". Plug in the school's backup drive so a copy is made.", "/usb", severity="warning",
                       dkey=f"usblate:{_dt.date.today().isoformat()}")
    except Exception as ex:   # noqa: BLE001
        print("USB watcher:", ex)


def _find_drive(did):
    for d in list_drives():
        if d["id"] == did:
            return d
    return None


def _drive_view(d):
    used = 100 - round(100 * d["free"] / d["total"]) if d.get("total") else 0
    st = d.get("last") or {}
    return dict(id=d["id"], name=d["name"], path=d["path"], fs=d["fs"], free=_gb(d["free"]), total=_gb(d["total"]),
                used=used, approved=d["approved"], readonly=d.get("readonly", False), last=st.get("last"), ok=st.get("ok"), tried=st.get("tried"),
                msg=st.get("msg", ""), size=st.get("size"))


@app.route("/usb")
@need("master")
def usb_page():
    S = g.S
    log = db.q("SELECT * FROM activity WHERE action IN ('USB backup','USB backup failed') ORDER BY id DESC LIMIT 25")
    return render_template("usb.html", when_opts=USB_WHEN, what_opts=USB_WHAT, keep_opts=USB_KEEP, log=log,
                           approved=list(_usb_approved().values()), has_pw=bool(db.secret_setting("usb_password")),
                           mac=sys.platform == "darwin", next_txt=usb_next_text(S))


@app.route("/api/usb")
@need("master")
def api_usb():
    drives = list_drives()
    USB["drives"] = drives
    run = USB["running"]
    return jsonify(drives=[_drive_view(d) for d in drives], running=dict(drive=run["drive"], secs=round(time.time() - run["since"]),
                   step=USB["progress"]) if run else None, last=USB["last"], next=usb_next_text())


@app.route("/usb/settings", methods=["POST"])
@need("master")
def usb_settings():
    f = request.form
    pick = lambda name, opts, d: f.get(name) if f.get(name) in [o[0] for o in opts] else d
    tm = f.get("usb_time", "18:00")
    if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", tm):
        tm = "18:00"
    try:
        gap = str(max(0, min(168, int(float(f.get("usb_gap") or 6)))))
        keep_n = str(max(1, min(500, int(f.get("usb_keep_n") or 30))))
    except ValueError:
        gap, keep_n = "6", "30"
    folder = re.sub(r'[\\/:*?"<>|]', "", clean(f.get("usb_folder")))[:60] or "SMC GR Finder Backups"
    vals = {"usb_on": "1" if f.get("usb_on") else "0", "usb_when": pick("usb_when", USB_WHEN, "both"), "usb_time": tm,
            "usb_gap": gap, "usb_what": pick("usb_what", USB_WHAT, "full"), "usb_keep": pick("usb_keep", USB_KEEP, "smart"),
            "usb_keep_n": keep_n, "usb_only_approved": "1" if f.get("usb_only_approved") else "0",
            "usb_verify": "1" if f.get("usb_verify") else "0", "usb_alerts": "1" if f.get("usb_alerts") else "0",
            "usb_eject": "1" if f.get("usb_eject") else "0", "usb_folder": folder,
            "usb_encrypt": "1" if f.get("usb_encrypt") and sys.platform == "darwin" else "0"}
    pw, pw2 = f.get("usb_password", ""), f.get("usb_password2", "")
    if pw or pw2:
        if pw != pw2:
            flash("The two backup passwords don't match — nothing was saved.", "error")
            return redirect(url_for("usb_page") + "#options")
        if len(pw) < 8:
            flash("The backup password must be at least 8 characters — nothing was saved.", "error")
            return redirect(url_for("usb_page") + "#options")
        db.save_settings({"usb_password": pw})
        audit("Settings changed", "USB backup: backup password set")
    if vals["usb_encrypt"] == "1" and not db.secret_setting("usb_password"):
        flash("Choose a backup password to use password protection.", "error")
        vals["usb_encrypt"] = "0"
    what = (f"USB backup: {'on' if vals['usb_on'] == '1' else 'off'}, {vals['usb_when']} {tm}, {vals['usb_what']}, keep {vals['usb_keep']}, "
            f"{'password' if vals['usb_encrypt'] == '1' else 'no password'}, approved drives only {vals['usb_only_approved']}, "
            f"verify {vals['usb_verify']}, alerts {vals['usb_alerts']}, eject {vals['usb_eject']}")
    if db.change_settings(vals, g.user["username"], what):
        audit("Settings changed", what)
    flash("✓ USB backup options saved.")
    return redirect(url_for("usb_page") + "#options")


@app.route("/usb/approve", methods=["POST"])
@need("master")
def usb_approve():
    did, name = request.form.get("id", ""), clean(request.form.get("name"))[:60]
    lst = [d for d in _usb_approved().values() if d["id"] != did]
    if request.form.get("forget") != "1" and did:
        lst.append({"id": did, "name": name or "Drive", "added": _dt.datetime.now().strftime("%Y-%m-%d")})
        audit("Settings changed", f"USB backup: drive '{name}' approved")
    else:
        audit("Settings changed", f"USB backup: drive '{name}' removed from approved drives")
    db.save_settings({"usb_drives": json.dumps(lst)})
    return jsonify(ok=True) if request.headers.get("X-CSRF") else redirect(url_for("usb_page"))


@app.route("/usb/run", methods=["POST"])
@need("master")
def usb_run():
    d = _find_drive(request.form.get("id", ""))
    if not d:
        return jsonify(ok=False, msg="That drive isn't plugged in any more.")
    if USB["running"]:
        return jsonify(ok=False, msg="A USB backup is already running.")
    if d.get("readonly"):
        return jsonify(ok=False, msg=f"'{d['name']}' is read-only on this computer, so nothing can be copied onto it.")
    threading.Thread(target=run_usb_backup, args=(d, "manual", g.user["username"]), daemon=True).start()
    return jsonify(ok=True, msg=f"Backing up to {d['name']}…")


@app.route("/usb/eject", methods=["POST"])
@need("master")
def usb_eject():
    d = _find_drive(request.form.get("id", ""))
    if not d:
        return jsonify(ok=False, msg="That drive isn't plugged in.")
    if USB["running"]:
        return jsonify(ok=False, msg="Wait for the backup to finish first.")
    ok = eject_drive(d)
    return jsonify(ok=ok, msg=f"'{d['name']}' can be unplugged now." if ok else
                   f"Couldn't eject '{d['name']}' — close any windows using it and try again.")


@app.route("/api/usb/files")
@need("master")
def usb_files():
    d = _find_drive(request.args.get("id", ""))
    if not d:
        return jsonify(files=[], msg="That drive isn't plugged in.")
    folder = os.path.join(d["path"], (g.S.get("usb_folder") or "SMC GR Finder Backups"))
    files = []
    if os.path.isdir(folder):
        for f in sorted(os.listdir(folder), reverse=True):
            m = USB_NAME.match(f)
            if m:
                files.append(dict(name=f, when=f"{m.group(1)} {m.group(2)}:{m.group(3)}", type=m.group(4),
                                  size=_gb(os.path.getsize(os.path.join(folder, f)))))
    return jsonify(files=files, folder=folder)


@app.route("/usb/restore", methods=["POST"])
@need("master")
def usb_restore():
    d = _find_drive(request.form.get("id", ""))
    name = request.form.get("file", "")
    if not d or not USB_NAME.match(name):
        flash("That backup or drive wasn't found.", "error")
        return redirect(url_for("usb_page"))
    src = os.path.join(d["path"], (g.S.get("usb_folder") or "SMC GR Finder Backups"), name)
    if not os.path.isfile(src):
        flash("That backup isn't on the drive any more.", "error")
        return redirect(url_for("usb_page"))
    os.makedirs(BACKUP_DIR, exist_ok=True)
    local = f"smc_gr_{_dt.datetime.now():%Y-%m-%d_%H%M%S}_uploaded.db"
    dest = os.path.join(BACKUP_DIR, local)
    tmp = tempfile.mkdtemp(prefix="smc_usbr_")
    try:
        if name.endswith(".db"):
            shutil.copy2(src, dest)
        elif name.endswith(".zip"):
            with zipfile.ZipFile(src) as z:
                inner = next((n for n in z.namelist() if n.endswith("smc_gr_data.db")), None)
                if not inner:
                    raise Bad("That zip has no database inside.")
                z.extract(inner, tmp)
                shutil.move(os.path.join(tmp, inner), dest)
        else:
            pw = request.form.get("password") or db.secret_setting("usb_password")
            mnt = os.path.join(tmp, "mnt")
            os.makedirs(mnt)
            r = subprocess.run(["hdiutil", "attach", "-nobrowse", "-readonly", "-mountpoint", mnt, "-stdinpass", src],
                               input=pw.encode(), capture_output=True, timeout=300)
            if r.returncode != 0:
                raise Bad("Couldn't open the password-protected backup — wrong password?")
            try:
                inner = next((os.path.join(root, f) for root, _d, fs in os.walk(mnt) for f in fs if f == "smc_gr_data.db"), None)
                if not inner:
                    raise Bad("That backup has no database inside.")
                shutil.copy2(inner, dest)
            finally:
                _run("hdiutil", "detach", mnt, "-force", timeout=60)
        inspect_backup(dest)
    except Bad as ex:
        if os.path.exists(dest):
            os.remove(dest)
        flash(str(ex), "error")
        return redirect(url_for("usb_page"))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    audit("Backup uploaded", f"From USB drive '{d['name']}': {name} → {local}")
    return redirect(url_for("restore_check", name=local))


# ---------------------------------------------------------------- about & legal (open to everyone)
LEGAL_DOCS = ("about", "licenses", "eula", "terms", "privacy")


@app.route("/about")
def about():
    return redirect(url_for("legal", doc="about"))


def legal_page(doc):
    return legal_view(doc)


app.add_url_rule("/legal/<doc>", "legal", legal_page)


def legal_view(doc):
    if doc not in LEGAL_DOCS:
        abort(404)
    u = db.user(session.get("user", ""))
    viewer = u if (u and u["active"] and session.get("pv") == u["pwhash"][:16]) else None
    g.user = viewer
    is_master = bool(viewer) and viewer["role"] == "master"
    titles = {"about": "About", "licenses": "Open-source components", **{k: v[0] for k, v in legal.DOC_META.items()}}
    ctx = dict(doc=doc, viewer=viewer, is_master=is_master, page_title=titles[doc], product=legal.PRODUCT, vendor=legal.VENDOR,
               copyright=legal.COPYRIGHT, build=legal.BUILD, docs_meta=legal.DOC_META, comps=legal.components(),
               accept=bool(request.args.get("accept")) and doc == "eula" and is_master,
               meta=legal.DOC_META.get(doc), text=legal.DOCS.get(doc))
    if is_master and doc == "about":
        size = os.path.getsize(DB_PATH) if os.path.exists(DB_PATH) else 0
        ctx.update(sysinfo=legal.system_info(), db_size=f"{size / 1048576:.1f} MB", n_students=db.count(),
                   n_users=len(db.users()), uptime=uptime_txt())
    return render_template("legal.html", **ctx)


@app.route("/legal/eula/accept", methods=["POST"])
@need("master")
def eula_accept():
    if not request.form.get("agree"):
        flash("Please tick the box to accept the license agreement.", "error")
        return redirect(url_for("legal", doc="eula", accept=1))
    when = _dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    db.save_settings({"eula_version": legal.EULA_VERSION, "eula_by": g.user["username"], "eula_at": when})
    audit("License accepted", f"End-User License Agreement v{legal.EULA_VERSION} accepted on behalf of {g.S['school_name']}")
    flash(f"✓ Thank you — License Agreement v{legal.EULA_VERSION} accepted.")
    return redirect(url_for("dashboard"))


def sees_everyone():
    return LEVEL[g.user["role"]] >= 2          # Master + Administrative; Local users only see their own activity


@app.route("/logs")
@need("local")
@logs_allowed
def logs():
    full = sees_everyone()
    q, action = request.args.get("q", ""), request.args.get("action", "")
    user = request.args.get("user", "") if full else g.user["username"]
    total, rows = db.activity(q, action, user)
    if full:
        actions, users_ = db.activity_choices()
    else:
        actions = [r[0] for r in db.q("SELECT DISTINCT action FROM activity WHERE username=? ORDER BY action", user)]
        users_ = [user]
    return render_template("logs.html", rows=rows, total=total, q=q, action=action, user=user if full else "",
                           actions=actions, users=users_, bad_actions=BAD_ACTIONS, full=full)


@app.route("/monitor")
@need("local")
@logs_allowed
def monitor():
    icons = {k: str(ui.ic(k, 20)) for k in ("users", "key", "alert", "plus", "pulse", "trash")}
    return render_template("monitor.html", bad_actions=sorted(BAD_ACTIONS), full=sees_everyone(),
                           is_master=g.user["role"] == "master", icons_js=icons)


@app.route("/api/monitor")
@need("local")
@logs_allowed
def api_monitor():
    now = time.time()
    full = sees_everyone()
    for k in [k for k, v in ONLINE.items() if now - v["seen"] > 300]:
        ONLINE.pop(k, None)
    avs = db.avatar_versions()
    online = []
    for v in sorted(ONLINE.values(), key=lambda v: now - v["seen"]):
        o = {**v, "ago": now - v["seen"], "avstyle": ui.avatar_style(v["username"]),
             "avatar": url_for("avatar", name=v["username"], v=avs[v["username"]]) if v["username"] in avs else ""}
        if not full:
            o.pop("ip", None)
            o.pop("page", None)
        online.append(o)
    today, alerts, blocked, feed = db.monitor_data(None if full else g.user["username"])
    for r in feed:
        r.pop("meta", None)
    S = g.S
    rows = [["Status", "Running", "on"], ["Running for", uptime_txt(), ""], ["Students", f"{db.count():,}", ""]]
    if full:
        size = os.path.getsize(DB_PATH) if os.path.exists(DB_PATH) else 0
        lan = S["lan_access"] == "1"
        rows += [["Wi-Fi address", f"http://{lan_ip()}:{S['port']}" if lan else "Only this laptop", "on" if lan else ""],
                 ["Allowed devices", ", ".join(S["ip_allow"].split()) or "Any on the Wi-Fi", ""],
                 ["Alerts & AI", "On" if S["ai_watch_on"] == "1" else "Off", "on" if S["ai_watch_on"] == "1" else "bad"],
                 ["Daily backups", "On" if S["backup_daily"] == "1" else "Off", "on" if S["backup_daily"] == "1" else "warn"],
                 ["Email alerts", "On" if S["email_on"] == "1" else "Off", "on" if S["email_on"] == "1" else ""],
                 ["Users", str(len(db.users())), ""], ["Requests served", f"{STATS['requests']:,}", ""],
                 ["Database size", f"{size / 1048576:.1f} MB", ""]]
    return jsonify(online=online, today=today, alerts=alerts, blocked=blocked, feed=feed, server={"rows": rows})


LOG_FILE = os.path.join(BASE_DIR, "logs", "app.log")
NOISY = re.compile(r'"GET /(api/notifications|api/monitor|api/console|icon|favicon\.ico|logo|avatar/)')


@app.route("/api/console")
@need("master")
def api_console():
    """The last lines the server printed (logs/app.log), for the Live Monitor's console."""
    if not os.path.exists(LOG_FILE):
        return jsonify(lines=[], note="No server log yet — it appears when the app is started with "
                                      "'Start SMC GR Finder.command' or the Desktop button.")
    with open(LOG_FILE, "rb") as fh:
        fh.seek(0, os.SEEK_END)
        fh.seek(max(0, fh.tell() - 200_000))
        lines = fh.read().decode("utf-8", "replace").splitlines()[1:]
    if request.args.get("all") != "1":
        lines = [l for l in lines if not NOISY.search(l)]
    return jsonify(lines=[l[:400] for l in lines[-250:]])


@app.route("/monitor/kick/<name>", methods=["POST"])
@need("master")
def monitor_kick(name):
    if name != g.user["username"] and db.user(name):
        FORCE_OUT[name] = time.time()
        for k in [k for k in ONLINE if k[0] == name]:
            ONLINE.pop(k, None)
        audit("Signed out by Master", f"{name} was signed out on all devices")
    return jsonify(ok=True)


@app.route("/logs.csv")
@need("local")
@logs_allowed
def logs_csv():
    _, rows = db.activity(request.args.get("q", ""), request.args.get("action", ""),
                          request.args.get("user", "") if sees_everyone() else g.user["username"], limit=None)
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["Time", "User", "Access", "IP address", "Action", "Details"])
    for r in rows:
        w.writerow([r["ts"], r["username"], ROLES.get(r["role"], r["role"]), r["ip"], r["action"], r["detail"]])
    return Response("﻿" + buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=smc_activity_log.csv"})


# ================================================================ start
if __name__ == "__main__":
    S = db.settings()
    port = int(S["port"])
    local_only = "--local-only" in sys.argv or S["lan_access"] != "1"
    url = f"http://127.0.0.1:{port}"
    with socket.socket() as probe:
        already = probe.connect_ex(("127.0.0.1", port)) == 0
    if already:
        print(f"\n  {S['school_name']} {APP_TITLE} is already running: {url}\n")
        if "--no-browser" not in sys.argv:
            webbrowser.open(url)
        sys.exit(0)
    print(f"\n  {S['school_name']} · {APP_TITLE}")
    print(f"  On this computer:      {url}")
    if not local_only:
        print(f"  Other phones / PCs on the same Wi-Fi:  http://{lan_ip()}:{port}")
    else:
        print("  Other devices: blocked (turn on in Settings → IP & network)")
    print("  Press Ctrl+C to stop.\n")
    if "--no-browser" not in sys.argv:
        threading.Timer(1.2, lambda: webbrowser.open(url)).start()
    threading.Thread(target=daily_backup_loop, daemon=True).start()
    write_state_file()                       # tells the Desktop button which port to use
    threading.Thread(target=usb_watch_loop, daemon=True).start()   # automatic USB / external drive backups
    threading.Thread(target=health_scan, daemon=True).start()      # warm up the data-health numbers for the dashboard
    threading.Thread(target=wipe_watch_loop, daemon=True).start()  # finishes a wipe after its 30 minutes
    if S.get("keep_awake") == "1":
        keep_awake(True)
    app.run(host="127.0.0.1" if local_only else "0.0.0.0", port=port, debug=False, threaded=True)
