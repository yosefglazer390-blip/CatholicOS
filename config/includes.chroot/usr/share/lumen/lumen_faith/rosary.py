"""Mysteries of the Rosary and the step-by-step order of prayers."""
from .prayers import PRAYER_TEXT

MYSTERIES = {
    "Joyful": [
        ("The Annunciation", "Humility", "Luke 1:26-38"),
        ("The Visitation", "Love of neighbor", "Luke 1:39-56"),
        ("The Nativity", "Poverty of spirit", "Luke 2:1-20"),
        ("The Presentation in the Temple", "Obedience", "Luke 2:22-38"),
        ("The Finding of Jesus in the Temple", "Joy in finding Jesus", "Luke 2:41-52"),
    ],
    "Luminous": [
        ("The Baptism of Jesus", "Openness to the Holy Spirit", "Matthew 3:13-17"),
        ("The Wedding at Cana", "To Jesus through Mary", "John 2:1-12"),
        ("The Proclamation of the Kingdom", "Repentance and trust in God", "Mark 1:14-15"),
        ("The Transfiguration", "Desire for holiness", "Luke 9:28-36"),
        ("The Institution of the Eucharist", "Adoration", "Luke 22:14-20"),
    ],
    "Sorrowful": [
        ("The Agony in the Garden", "Sorrow for sin", "Luke 22:39-46"),
        ("The Scourging at the Pillar", "Purity", "Mark 15:15"),
        ("The Crowning with Thorns", "Courage", "Matthew 27:27-31"),
        ("The Carrying of the Cross", "Patience", "John 19:16-17"),
        ("The Crucifixion", "Perseverance", "Luke 23:33-46"),
    ],
    "Glorious": [
        ("The Resurrection", "Faith", "Mark 16:1-7"),
        ("The Ascension", "Hope", "Acts 1:6-11"),
        ("The Descent of the Holy Spirit", "Love of God", "Acts 2:1-4"),
        ("The Assumption of Mary", "Grace of a happy death", "Revelation 12:1"),
        ("The Coronation of Mary", "Trust in Mary's intercession", "Revelation 12:1"),
    ],
}

# Monday=0 ... Sunday=6
BY_WEEKDAY = ["Joyful", "Sorrowful", "Glorious", "Luminous", "Sorrowful", "Joyful", "Glorious"]
DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def mysteries_for(d):
    return BY_WEEKDAY[d.weekday()]


def steps(set_name):
    """List of (bead_kind, heading, text). bead_kind: cross|large|small|none."""
    P = PRAYER_TEXT
    out = [
        ("cross", "Sign of the Cross", P["Sign of the Cross"]),
        ("cross", "Apostles' Creed", P["Apostles' Creed"]),
        ("large", "Our Father", P["Our Father"]),
    ]
    for i, intent in enumerate(["for an increase of Faith", "for an increase of Hope",
                                "for an increase of Charity"], 1):
        out.append(("small", f"Hail Mary {i} of 3 — {intent}", P["Hail Mary"]))
    out.append(("none", "Glory Be", P["Glory Be"]))
    for n, (title, fruit, ref) in enumerate(MYSTERIES[set_name], 1):
        intro = (f"The {['First','Second','Third','Fourth','Fifth'][n-1]} {set_name} Mystery: "
                 f"{title}\n\nFruit of the mystery: {fruit}\nRead: {ref}")
        out.append(("large", f"Decade {n}: {title}", intro + "\n\n" + P["Our Father"]))
        for h in range(1, 11):
            out.append(("small", f"Decade {n} · Hail Mary {h} of 10", P["Hail Mary"]))
        out.append(("none", f"Decade {n} · Glory Be & Fatima Prayer",
                    P["Glory Be"] + "\n\n" + P["Fatima Prayer"]))
    out.append(("none", "Hail, Holy Queen", P["Hail, Holy Queen"]))
    out.append(("none", "Closing Prayer", P["Rosary Closing Prayer"]))
    out.append(("cross", "Sign of the Cross", P["Sign of the Cross"]))
    return out
