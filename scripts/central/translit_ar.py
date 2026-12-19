#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Arabic -> Latin transliteration for team and venue names (owner approval, 19 Dec 2026).

Names with a well-known official English form use it; everything else follows the usual
Egyptian transliteration (الغابة -> El Ghaba, مدينة نصر -> Madinet Nasr).

Usage: translit_ar.py [--write] [--sample N]
  without --write it only prints a sample and counts, nothing is stored.
"""
import re
import sqlite3
import sys

DB = "/tmp/central/multi_v3.db"

OFFICIAL = {
    # well-known official English names first
    "الاهلي": "Al Ahly", "الأهلي": "Al Ahly", "الزمالك": "Zamalek", "سموحة": "Smouha",
    "سبورتنج": "Sporting", "الاتحاد السكندري": "Al Ittihad Alexandria", "الجزيرة": "Gezira",
    "بيراميدز": "Pyramids", "المصري": "Al Masry", "الاسماعيلي": "Ismaily",
    "طلائع الجيش": "Tala'ea El Gaish", "اتحاد الشرطة": "Police Union", "الداخلية": "El Dakhlia",
    "حرس الحدود": "Haras El Hodoud", "المقاولون العرب": "Arab Contractors", "انبي": "ENPPI",
    "إنبي": "ENPPI", "بتروجيت": "Petrojet", "بتروسبورت": "Petrosport", "وادي دجلة": "Wadi Degla",
    "البنك الأهلي": "National Bank of Egypt", "بنك مصر": "Banque Misr", "القناة": "Canal",
    "السكة الحديد": "Egyptian Railways", "المصرية للاتصالات": "Telecom Egypt",
    "مصر للتامين": "Misr Insurance", "مصر للتأمين": "Misr Insurance",
    # frequent Cairo / Delta club names
    "الشمس": "El Shams", "الجيش": "El Geish", "المصرية الاتصالات": "Telecom Egypt", "البطل": "El Batal", "الحوار": "El Hewar", "الترام": "El Tram", "النوبي": "El Nubi", "الحرمين": "El Haramein", "الزهور": "El Zohour", "هليوبوليس": "Heliopolis",
    "مدينة نصر": "Madinet Nasr", "الترام السكندري": "El Tram El Sekandari", "الحوار": "El Hewar",
    "مصر للبترول": "Misr Petroleum", "أصحاب الجياد": "Ashbab El Giyad",
    "الأوليمبي": "El Olympi", "الاوليمبي": "El Olympi", "شباب بلقاس": "Shabab Belqas",
    "القاهرة": "Cairo", "مركز شباب الحرمين": "Markaz Shabab El Haramein",
    "جزيرة الورد": "Geziret El Ward", "هليوليدو": "Heliolido", "النوبي العام": "El Nubi El Am",
    "مركز شباب ستاد المنصورة": "Markaz Shabab Mansoura Stadium", "الطيران": "El Tayaran",
    "النصر": "El Nasr", "المعادي": "Maadi", "الصيد": "El Seid", "6 أكتوبر": "6th of October",
    "المنتصر": "El Montaser", "ريباوند": "Rebound", "وادي دجلة شيراتون": "Wadi Degla Sheraton",
    "مركز شباب الجزيرة": "Markaz Shabab Gezira", "اليخت": "El Yacht",
    "حدائق الأهرام": "Hadayek El Ahram", "وادي دجلة النخيل": "Wadi Degla El Nakheel",
    "الرواد": "El Rowad", "التجمع هايتس": "Tagamoa Heights",
    "هليوبوليس الشروق": "Heliopolis El Shorouk", "البطل الأولمبي": "El Batal El Olympi",
    "مركز شباب دمياط": "Markaz Shabab Damietta", "جرين هيلز": "Green Hills",
    "الغابة": "El Ghaba", "الزهور التجمع": "El Zohour El Tagamoa", "ميت غمر": "Mit Ghamr",
    "بلاتينيوم": "Platinum", "سان مارك": "San Mark", "وادي دجلة المعادي": "Wadi Degla Maadi",
    "وادي دجلة لوتس": "Wadi Degla Lotus", "دجلة المعادي": "Degla Maadi",
    "مركز شباب روض الفرج": "Markaz Shabab Rod El Farag", "الشوتنج": "Shooting",
    "الأنفوشي": "El Anfoushi", "نجوم النصر": "Negoum El Nasr", "الفتح": "El Fath",
    "المسلمين": "El Muslimin", "الكهرباء": "Electricity", "الموهوبين": "El Mawhoobin",
    "القاهرة الجديدة": "New Cairo", "الشيخ زايد": "Sheikh Zayed", "زايد يونايتد": "Zayed United",
    "طنطا": "Tanta", "دمنهور": "Damanhour", "المنصورة": "El Mansoura", "اسيوط": "Assiut",
    "أسيوط": "Assiut", "سوهاج": "Sohag", "قنا": "Qena", "الأقصر": "Luxor", "الغردقة": "Hurghada",
    "أسوان": "Aswan", "ملوي": "Mallawi", "المنيا": "Minya", "بني سويف": "Beni Suef",
    "الفيوم": "Fayoum", "كفر الشيخ": "Kafr El Sheikh", "دسوق": "Desouk",
    "بلدية المحلة": "Baladeyet El Mahalla", "العبور": "El Obour", "15 مايو": "15 May",
    "الشرقية": "El Sharkia", "الإسكندرية": "Alexandria", "المحلة": "El Mahalla",
}

LETTERS = [
    ("الله", "Allah"), ("ال", "El "), ("أ", "A"), ("إ", "E"), ("آ", "A"), ("ا", "A"),
    ("ب", "b"), ("ت", "t"), ("ث", "th"), ("ج", "g"), ("ح", "h"), ("خ", "kh"), ("د", "d"),
    ("ذ", "z"), ("ر", "r"), ("ز", "z"), ("س", "s"), ("ش", "sh"), ("ص", "s"), ("ض", "d"),
    ("ط", "t"), ("ظ", "z"), ("ع", "'"), ("غ", "gh"), ("ف", "f"), ("ق", "q"), ("ك", "k"),
    ("ل", "l"), ("م", "m"), ("ن", "n"), ("ه", "h"), ("و", "w"), ("ي", "y"), ("ى", "a"),
    ("ة", "a"), ("ء", "'"), ("ئ", "'"), ("ؤ", "'"),
]
MARKS = "ًٌٍَُِّْـ"


def translit(name):
    if not name:
        return ""
    raw = name.strip()
    if raw in OFFICIAL:
        return OFFICIAL[raw]
    # parenthetical squad letters: (أ) (ب) (ج)
    m = re.search(r"(?:\(([أبجد])\)|\s([أبجد]))\s*$", raw)
    suffix = ""
    if m:
        _l = m.group(1) or m.group(2)
        suffix = " (%s)" % {"أ": "A", "ب": "B", "ج": "C", "د": "D"}[_l]
        raw = raw[:m.start()].strip()
        if raw in OFFICIAL:
            return OFFICIAL[raw] + suffix
    out = []
    i = 0
    while i < len(raw):
        ch = raw[i]
        if ch in MARKS or ch == " ":
            out.append(" " if ch == " " else "")
            i += 1
            continue
        for ar, lat in LETTERS:
            if raw.startswith(ar, i):
                out.append(lat)
                i += len(ar)
                break
        else:
            out.append(ch)
            i += 1
    s = "".join(out)
    s = re.sub(r"\s+", " ", s).strip()
    # Arabic script drops short vowels: open a run of three or more consonants with a single 'a'
    def _vowels(w):
        out = ""
        run = 0
        for i, ch in enumerate(w):
            if ch.lower() in "aeiou'":
                run = 0
                out += ch
                continue
            run += 1
            out += ch
            if run >= 3 and i + 1 < len(w) and w[i+1].lower() not in "aeiou'":
                out += "a"
                run = 0
        return out
    s = " ".join(_vowels(w) if w.lower() not in ("el", "al") else w for w in s.split(" "))
    s = re.sub(r"^(El|Al) ", lambda m: m.group(1) + " ", s)
    # tidy word starts
    words = []
    for w in s.split(" "):
        if not w:
            continue
        words.append(w[0].upper() + w[1:] if w[0].islower() else w)
    return " ".join(words)


def main():
    write = "--write" in sys.argv
    sample = 35
    for a in sys.argv[1:]:
        if a.startswith("--sample="):
            sample = int(a.split("=", 1)[1])
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    teams = list(con.execute("select id,name_ar from teams where coalesce(name_en,'')='' order by id"))
    venues = list(con.execute("select id,name_ar from venues order by id"))
    print("teams to name:", len(teams), "| venues:", len(venues))
    print("--- sample (first %d teams)" % sample)
    for r in teams[:sample]:
        print("  %-28s -> %s" % (r["name_ar"], translit(r["name_ar"])))
    print("--- sample venues")
    for r in venues[:12]:
        print("  %-28s -> %s" % (r["name_ar"], translit(r["name_ar"])))
    if not write:
        print("dry run — nothing stored")
        return
    for r in teams:
        con.execute("update teams set name_en=? where id=?", (translit(r["name_ar"]), r["id"]))
    cols = [d[1] for d in con.execute("pragma table_info(venues)")]
    if "name_en" not in cols:
        con.execute("alter table venues add column name_en text")
    for r in venues:
        con.execute("update venues set name_en=? where id=?", (translit(r["name_ar"]), r["id"]))
    con.commit()
    print("stored:", len(teams), "team names,", len(venues), "venue names")


if __name__ == "__main__":
    main()
