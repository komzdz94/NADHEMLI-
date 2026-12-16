"""
Seeds the BNC (profession libérale / non-commerciale) track.

Unlike the ANAE import, this list is NOT taken from one single official
registry page (no equivalent public searchable list was found for every
regulated profession during this project's research). It is marked
verified=False for every row: confirm each profession's BNC eligibility
and any required ordre/agrément professionnel against the CIDTA and the
relevant professional order before relying on it for a real declaration.

Run:  PYTHONPATH=. python3 app/seed_professions.py
"""
from app.core.database import SessionLocal
from app.models.models import Activity

SOURCE = "طرح نموذج أولي، يحتاج مراجعة قانونية/مهنية قبل الاعتماد"

PROFESSIONS = [
    # (name_ar, name_fr)
    ("طبيب", "Médecin"),
    ("طبيب أسنان", "Chirurgien-dentiste"),
    ("صيدلي", "Pharmacien"),
    ("موثّق", "Notaire"),
    ("محامٍ", "Avocat"),
    ("محضر قضائي", "Huissier de justice"),
    ("محاسب معتمد", "Comptable agréé"),
    ("خبير محاسب", "Expert-comptable"),
    ("مفوض بالحسابات (Commissaire aux comptes)", "Commissaire aux comptes"),
    ("مهندس", "Ingénieur"),
    ("مهندس معماري", "Architecte"),
    ("خبير عقاري", "Expert immobilier"),
    ("مستشار قانوني أو ضريبي", "Conseil juridique ou fiscal"),
    ("فنان أو كاتب", "Artiste ou auteur"),
    ("مترجم محلّف", "Traducteur assermenté"),
    ("مهنة حرة أخرى", "Autre profession libérale"),
]


def run():
    db = SessionLocal()
    try:
        existing = {a.name_ar for a in db.query(Activity.name_ar).filter(Activity.activity_kind == "profession")}
        added = 0
        for name_ar, name_fr in PROFESSIONS:
            if name_ar in existing:
                continue
            db.add(Activity(
                code=None,
                activity_kind="profession",
                domain="المهن الحرة وغير التجارية",
                category=name_ar,
                name_ar=name_ar,
                name_fr=name_fr,
                name_en=None,
                applicable_regimes=["bnc_simplifie"],
                source=SOURCE,
                verified=False,
            ))
            added += 1
        db.commit()
        print(f"Seeded {added} professions ({len(PROFESSIONS)} total, {len(PROFESSIONS)-added} already present).")
    finally:
        db.close()


if __name__ == "__main__":
    run()
