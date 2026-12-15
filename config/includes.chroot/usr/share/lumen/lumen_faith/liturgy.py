"""Liturgical calendar for the Roman Rite (ordinary form), computed offline.

Covers seasons, liturgical colors, week names, Sundays, moveable feasts,
the main fixed solemnities/feasts and a family-friendly selection of
memorials. Region "US" follows USCCB transfers (Epiphany, Ascension and
Corpus Christi on Sunday) and US holy days of obligation; region
"UNIVERSAL" keeps them on their traditional days.

This is a teaching/family aid, not an official Ordo.
"""
from datetime import date, timedelta

# Ranks (lower number wins)
PRIVILEGED = 1      # Triduum, Christmas, Easter octave, Ash Wed, Holy Week
SEASON_SUNDAY = 2   # Sundays of Advent, Lent, Easter
SOLEMNITY = 3
ALL_SOULS = 4
FEAST_LORD = 5
SUNDAY = 6          # Sundays of Christmas season and Ordinary Time
FEAST = 7
PRIV_WEEKDAY = 8    # Dec 17-24, weekdays of Lent
MEMORIAL = 9
OPT_MEMORIAL = 10
WEEKDAY = 11

RANK_NAMES = {
    SOLEMNITY: "Solemnity", FEAST_LORD: "Feast", FEAST: "Feast",
    MEMORIAL: "Memorial", OPT_MEMORIAL: "Optional Memorial",
}

COLOR_HEX = {
    "violet": "#6b3fa0", "white": "#d9c27a", "green": "#2e7d32",
    "red": "#c62828", "rose": "#e07aa0",
}

# (month, day): (name, rank, color, region)  region None = everywhere
FIXED = {
    (1, 1): ("Mary, the Holy Mother of God", SOLEMNITY, "white", None),
    (1, 2): ("Sts. Basil the Great and Gregory Nazianzen", MEMORIAL, "white", None),
    (1, 4): ("St. Elizabeth Ann Seton", MEMORIAL, "white", "US"),
    (1, 17): ("St. Anthony, Abbot", MEMORIAL, "white", None),
    (1, 21): ("St. Agnes, Virgin and Martyr", MEMORIAL, "red", None),
    (1, 24): ("St. Francis de Sales", MEMORIAL, "white", None),
    (1, 25): ("The Conversion of St. Paul the Apostle", FEAST, "white", None),
    (1, 28): ("St. Thomas Aquinas", MEMORIAL, "white", None),
    (1, 31): ("St. John Bosco", MEMORIAL, "white", None),
    (2, 2): ("The Presentation of the Lord", FEAST_LORD, "white", None),
    (2, 11): ("Our Lady of Lourdes", OPT_MEMORIAL, "white", None),
    (2, 14): ("Sts. Cyril and Methodius", MEMORIAL, "white", None),
    (2, 22): ("The Chair of St. Peter the Apostle", FEAST, "white", None),
    (3, 17): ("St. Patrick", OPT_MEMORIAL, "white", None),
    (3, 19): ("St. Joseph, Spouse of the Blessed Virgin Mary", SOLEMNITY, "white", None),
    (3, 25): ("The Annunciation of the Lord", SOLEMNITY, "white", None),
    (4, 25): ("St. Mark, Evangelist", FEAST, "red", None),
    (4, 29): ("St. Catherine of Siena", MEMORIAL, "white", None),
    (5, 1): ("St. Joseph the Worker", OPT_MEMORIAL, "white", None),
    (5, 3): ("Sts. Philip and James, Apostles", FEAST, "red", None),
    (5, 14): ("St. Matthias, Apostle", FEAST, "red", None),
    (5, 31): ("The Visitation of the Blessed Virgin Mary", FEAST, "white", None),
    (6, 13): ("St. Anthony of Padua", MEMORIAL, "white", None),
    (6, 24): ("The Nativity of St. John the Baptist", SOLEMNITY, "white", None),
    (6, 29): ("Sts. Peter and Paul, Apostles", SOLEMNITY, "red", None),
    (7, 3): ("St. Thomas, Apostle", FEAST, "red", None),
    (7, 11): ("St. Benedict, Abbot", MEMORIAL, "white", None),
    (7, 14): ("St. Kateri Tekakwitha", MEMORIAL, "white", "US"),
    (7, 22): ("St. Mary Magdalene", FEAST, "white", None),
    (7, 25): ("St. James, Apostle", FEAST, "red", None),
    (7, 26): ("Sts. Joachim and Anne, Parents of Mary", MEMORIAL, "white", None),
    (7, 31): ("St. Ignatius of Loyola", MEMORIAL, "white", None),
    (8, 4): ("St. John Vianney", MEMORIAL, "white", None),
    (8, 6): ("The Transfiguration of the Lord", FEAST_LORD, "white", None),
    (8, 8): ("St. Dominic", MEMORIAL, "white", None),
    (8, 10): ("St. Lawrence, Deacon and Martyr", FEAST, "red", None),
    (8, 11): ("St. Clare", MEMORIAL, "white", None),
    (8, 14): ("St. Maximilian Kolbe", MEMORIAL, "red", None),
    (8, 15): ("The Assumption of the Blessed Virgin Mary", SOLEMNITY, "white", None),
    (8, 22): ("The Queenship of the Blessed Virgin Mary", MEMORIAL, "white", None),
    (8, 24): ("St. Bartholomew, Apostle", FEAST, "red", None),
    (8, 27): ("St. Monica", MEMORIAL, "white", None),
    (8, 28): ("St. Augustine", MEMORIAL, "white", None),
    (8, 29): ("The Passion of St. John the Baptist", MEMORIAL, "red", None),
    (9, 8): ("The Nativity of the Blessed Virgin Mary", FEAST, "white", None),
    (9, 14): ("The Exaltation of the Holy Cross", FEAST_LORD, "red", None),
    (9, 15): ("Our Lady of Sorrows", MEMORIAL, "white", None),
    (9, 21): ("St. Matthew, Apostle and Evangelist", FEAST, "red", None),
    (9, 23): ("St. Pius of Pietrelcina (Padre Pio)", MEMORIAL, "white", None),
    (9, 29): ("Sts. Michael, Gabriel and Raphael, Archangels", FEAST, "white", None),
    (10, 1): ("St. Thérèse of the Child Jesus", MEMORIAL, "white", None),
    (10, 2): ("The Holy Guardian Angels", MEMORIAL, "white", None),
    (10, 4): ("St. Francis of Assisi", MEMORIAL, "white", None),
    (10, 7): ("Our Lady of the Rosary", MEMORIAL, "white", None),
    (10, 15): ("St. Teresa of Jesus (of Ávila)", MEMORIAL, "white", None),
    (10, 18): ("St. Luke, Evangelist", FEAST, "red", None),
    (10, 22): ("St. John Paul II", OPT_MEMORIAL, "white", None),
    (10, 28): ("Sts. Simon and Jude, Apostles", FEAST, "red", None),
    (11, 1): ("All Saints", SOLEMNITY, "white", None),
    (11, 2): ("The Commemoration of All the Faithful Departed (All Souls)", ALL_SOULS, "violet", None),
    (11, 9): ("The Dedication of the Lateran Basilica", FEAST_LORD, "white", None),
    (11, 11): ("St. Martin of Tours", MEMORIAL, "white", None),
    (11, 21): ("The Presentation of the Blessed Virgin Mary", MEMORIAL, "white", None),
    (11, 30): ("St. Andrew, Apostle", FEAST, "red", None),
    (12, 3): ("St. Francis Xavier", MEMORIAL, "white", None),
    (12, 6): ("St. Nicholas", OPT_MEMORIAL, "white", None),
    (12, 8): ("The Immaculate Conception of the Blessed Virgin Mary", SOLEMNITY, "white", None),
    (12, 9): ("St. Juan Diego", OPT_MEMORIAL, "white", None),
    (12, 12): ("Our Lady of Guadalupe", FEAST, "white", "US"),
    (12, 25): ("The Nativity of the Lord (Christmas)", PRIVILEGED, "white", None),
    (12, 26): ("St. Stephen, the First Martyr", FEAST, "red", None),
    (12, 27): ("St. John, Apostle and Evangelist", FEAST, "white", None),
    (12, 28): ("The Holy Innocents, Martyrs", FEAST, "red", None),
}

ORDINALS = ["", "First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh",
            "Eighth", "Ninth", "Tenth", "Eleventh", "Twelfth", "Thirteenth",
            "Fourteenth", "Fifteenth", "Sixteenth", "Seventeenth", "Eighteenth",
            "Nineteenth", "Twentieth", "Twenty-first", "Twenty-second",
            "Twenty-third", "Twenty-fourth", "Twenty-fifth", "Twenty-sixth",
            "Twenty-seventh", "Twenty-eighth", "Twenty-ninth", "Thirtieth",
            "Thirty-first", "Thirty-second", "Thirty-third", "Thirty-fourth"]
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def easter(year):
    """Gregorian Easter Sunday (anonymous algorithm)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month, day = divmod(h + l - 7 * m + 114, 31)
    return date(year, month, day + 1)


def sunday_on_or_before(d):
    return d - timedelta(days=(d.weekday() + 1) % 7)


def advent_start(year):
    christmas = date(year, 12, 25)
    advent4 = christmas - timedelta(days=((christmas.weekday() + 1) % 7) or 7)
    return advent4 - timedelta(days=21)


def epiphany(year, region):
    if region == "US":  # Sunday between Jan 2 and Jan 8
        d = date(year, 1, 2)
        return d + timedelta(days=(6 - d.weekday()) % 7)
    return date(year, 1, 6)


def baptism_of_lord(year, region):
    ep = epiphany(year, region)
    if ep.day in (7, 8):
        return ep + timedelta(days=1)          # Monday
    return ep + timedelta(days=(6 - ep.weekday()) % 7 or 7)  # following Sunday


def holy_family(year):
    """Sunday within the Christmas octave of `year`, else Dec 30."""
    for day in range(26, 32):
        d = date(year, 12, day)
        if d.weekday() == 6:
            return d
    return date(year, 12, 30)


class Year:
    """Key dates for the civil year."""

    def __init__(self, year, region="US"):
        self.year, self.region = year, region
        self.easter = easter(year)
        e = self.easter
        self.ash_wednesday = e - timedelta(days=46)
        self.lent1 = e - timedelta(days=42)
        self.palm_sunday = e - timedelta(days=7)
        self.holy_thursday = e - timedelta(days=3)
        self.good_friday = e - timedelta(days=2)
        self.holy_saturday = e - timedelta(days=1)
        self.ascension = e + timedelta(days=42 if region == "US" else 39)
        self.pentecost = e + timedelta(days=49)
        self.trinity = e + timedelta(days=56)
        self.corpus_christi = e + timedelta(days=63 if region == "US" else 60)
        self.sacred_heart = e + timedelta(days=68)
        self.immaculate_heart = e + timedelta(days=69)
        self.advent1 = advent_start(year)
        self.christ_the_king = self.advent1 - timedelta(days=7)
        self.epiphany = epiphany(year, region)
        self.baptism = baptism_of_lord(year, region)
        self.holy_family = holy_family(year)

    def moveable(self):
        e = self.easter
        return {
            self.ash_wednesday: ("Ash Wednesday", PRIVILEGED, "violet"),
            self.palm_sunday: ("Palm Sunday of the Passion of the Lord", PRIVILEGED, "red"),
            self.holy_thursday: ("Holy Thursday", PRIVILEGED, "white"),
            self.good_friday: ("Good Friday of the Passion of the Lord", PRIVILEGED, "red"),
            self.holy_saturday: ("Holy Saturday", PRIVILEGED, "violet"),
            e: ("Easter Sunday of the Resurrection of the Lord", PRIVILEGED, "white"),
            e + timedelta(days=7): ("Second Sunday of Easter (Divine Mercy Sunday)", PRIVILEGED, "white"),
            self.ascension: ("The Ascension of the Lord", PRIVILEGED, "white"),
            self.pentecost: ("Pentecost Sunday", PRIVILEGED, "red"),
            self.trinity: ("The Most Holy Trinity", SOLEMNITY, "white"),
            self.corpus_christi: ("The Most Holy Body and Blood of Christ (Corpus Christi)", SOLEMNITY, "white"),
            self.sacred_heart: ("The Most Sacred Heart of Jesus", SOLEMNITY, "white"),
            self.immaculate_heart: ("The Immaculate Heart of the Blessed Virgin Mary", MEMORIAL, "white"),
            self.christ_the_king: ("Our Lord Jesus Christ, King of the Universe", SOLEMNITY, "white"),
            self.epiphany: ("The Epiphany of the Lord", SOLEMNITY, "white"),
            self.baptism: ("The Baptism of the Lord", FEAST_LORD, "white"),
            self.holy_family: ("The Holy Family of Jesus, Mary and Joseph", FEAST_LORD, "white"),
        }


class Day:
    def __init__(self, d, season, color, title, rank, celebration=None,
                 commemoration=None, obligation=False):
        self.date = d
        self.season = season
        self.color = color
        self.title = title            # main name for the day
        self.rank = rank
        self.rank_name = RANK_NAMES.get(rank, "")
        self.celebration = celebration
        self.commemoration = commemoration
        self.holy_day_of_obligation = obligation

    @property
    def color_hex(self):
        return COLOR_HEX[self.color]

    def __repr__(self):
        return f"<Day {self.date} {self.season} {self.color}: {self.title}>"


def _season(d, region):
    """Return (season, color, title, rank) for the temporal cycle."""
    y = Year(d.year, region)
    wd = WEEKDAYS[d.weekday()]
    sunday = d.weekday() == 6

    # Christmas season (late December or early January)
    if d >= date(d.year, 12, 25) or d <= y.baptism:
        if d.month == 12 and date(d.year, 12, 25) <= d <= date(d.year, 12, 31) or d.month == 1 and d.day == 1:
            octave_day = (d - date(d.year if d.month == 12 else d.year - 1, 12, 25)).days + 1
            title = "Christmas" if octave_day == 1 else f"Day {octave_day} in the Octave of Christmas"
            return "Christmas", "white", title, PRIVILEGED if octave_day == 1 else PRIV_WEEKDAY
        title = "Second Sunday after Christmas" if sunday else f"{wd} of the Christmas season"
        return "Christmas", "white", title, (SUNDAY if sunday else WEEKDAY)

    # Advent
    if d >= y.advent1:
        week = (d - y.advent1).days // 7 + 1
        color = "rose" if sunday and week == 3 else "violet"
        if sunday:
            name = f"{ORDINALS[week]} Sunday of Advent" + (" (Gaudete Sunday)" if week == 3 else "")
            return "Advent", color, name, SEASON_SUNDAY
        if d.month == 12 and 17 <= d.day <= 24:
            return "Advent", color, f"Advent Weekday — {d.strftime('%B')} {d.day}", PRIV_WEEKDAY
        return "Advent", color, f"{wd} of the {ORDINALS[week]} Week of Advent", WEEKDAY

    # Lent and Holy Week
    if y.ash_wednesday <= d < y.holy_thursday:
        if d < y.lent1:
            return "Lent", "violet", f"{wd} after Ash Wednesday", PRIV_WEEKDAY
        week = (d - y.lent1).days // 7 + 1
        if week == 6:
            if sunday:
                return "Lent", "red", "Palm Sunday of the Passion of the Lord", PRIVILEGED
            return "Lent", "violet", f"{wd} of Holy Week", PRIVILEGED
        if sunday:
            name = f"{ORDINALS[week]} Sunday of Lent" + (" (Laetare Sunday)" if week == 4 else "")
            return "Lent", "rose" if week == 4 else "violet", name, SEASON_SUNDAY
        return "Lent", "violet", f"{wd} of the {ORDINALS[week]} Week of Lent", PRIV_WEEKDAY

    if y.holy_thursday <= d < y.easter:
        return "Sacred Paschal Triduum", "violet", wd, PRIVILEGED

    # Easter season
    if y.easter <= d <= y.pentecost:
        week = (d - y.easter).days // 7 + 1
        if week == 1:
            return "Easter", "white", f"{wd} within the Octave of Easter", PRIVILEGED
        if sunday:
            return "Easter", "white", f"{ORDINALS[week]} Sunday of Easter", SEASON_SUNDAY
        return "Easter", "white", f"{wd} of the {ORDINALS[week]} Week of Easter", WEEKDAY

    # Ordinary Time
    if d < y.ash_wednesday:
        # Week 1 begins the day after the Baptism of the Lord. When the
        # Baptism falls on a Monday (US), count from the Epiphany Sunday.
        ref = sunday_on_or_before(y.baptism)
        week = (sunday_on_or_before(d) - ref).days // 7 + 1
    else:
        week = 34 - (y.christ_the_king - sunday_on_or_before(d)).days // 7
    if sunday:
        return "Ordinary Time", "green", f"{ORDINALS[week]} Sunday in Ordinary Time", SUNDAY
    return "Ordinary Time", "green", f"{wd} of the {ORDINALS[week]} Week in Ordinary Time", WEEKDAY


def _fixed_for(d, region):
    """Fixed celebration for date d, applying the common transfers."""
    y = Year(d.year, region)
    key = (d.month, d.day)
    entry = FIXED.get(key)
    out = None
    if entry and entry[3] in (None, region):
        out = entry[:3]

    # Immaculate Conception on an Advent Sunday -> Monday
    ic = date(d.year, 12, 8)
    if ic.weekday() == 6:
        if d == ic:
            out = None
        elif d == ic + timedelta(days=1):
            out = FIXED[(12, 8)][:3]

    # St. Joseph: Lent Sunday -> Monday; Holy Week -> Saturday before Palm Sunday
    sj = date(d.year, 3, 19)
    sj_target = sj
    if y.palm_sunday <= sj <= y.easter:
        sj_target = y.palm_sunday - timedelta(days=1)
    elif sj.weekday() == 6:
        sj_target = sj + timedelta(days=1)
    if sj_target != sj:
        if d == sj:
            out = None
        elif d == sj_target:
            out = FIXED[(3, 19)][:3]

    # Annunciation: Holy Week / Easter octave -> Monday after 2nd Sunday of Easter;
    # Lent Sunday -> Monday
    an = date(d.year, 3, 25)
    an_target = an
    if y.palm_sunday <= an <= y.easter + timedelta(days=7):
        an_target = y.easter + timedelta(days=8)
    elif an.weekday() == 6:
        an_target = an + timedelta(days=1)
    if an_target != an:
        if d == an:
            out = None
        elif d == an_target:
            out = FIXED[(3, 25)][:3]
    return out


def is_obligation(d, region, title):
    if region != "US":
        return d.weekday() == 6 or (d.month, d.day) in {(1, 1), (1, 6), (3, 19), (6, 29), (8, 15), (11, 1), (12, 8), (12, 25)}
    if d.weekday() == 6:
        return True
    y = Year(d.year, region)
    if d == date(d.year, 12, 25) or title.startswith("The Immaculate Conception"):
        return True
    if d == y.ascension:
        return True
    if (d.month, d.day) in {(1, 1), (8, 15), (11, 1)}:
        return d.weekday() not in (0, 5)   # abrogated on Monday or Saturday
    return False


def day_info(d, region="US"):
    season, color, title, rank = _season(d, region)
    y = Year(d.year, region)
    candidates = []
    mv = y.moveable().get(d)
    if mv:
        candidates.append(mv)
    fx = _fixed_for(d, region)
    if fx:
        candidates.append(fx)
    celebration = None
    commemoration = None
    for name, crank, ccolor in sorted(candidates, key=lambda c: c[1]):
        if crank < rank or (crank == rank and crank == PRIVILEGED):
            title, rank, color = name, crank, ccolor
            celebration = name
            break
        if crank in (MEMORIAL, OPT_MEMORIAL) and rank == PRIV_WEEKDAY:
            commemoration = name
            break
    if celebration is None and commemoration is None:
        # Optional memorials are shown alongside an ordinary weekday
        for name, crank, ccolor in candidates:
            if crank == OPT_MEMORIAL and rank == WEEKDAY:
                commemoration = name
    obligation = is_obligation(d, region, title)
    return Day(d, season, color, title, rank, celebration, commemoration, obligation)


if __name__ == "__main__":
    import sys
    start = date.today()
    for i in range(int(sys.argv[1]) if len(sys.argv) > 1 else 14):
        print(day_info(start + timedelta(days=i)))
