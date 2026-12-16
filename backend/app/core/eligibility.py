"""
Tax-regime eligibility rules for Algeria.

Kept as one independent module so these rules can be corrected or extended
without touching API routes, the database schema, or any frontend code --
exactly what was asked for ("قواعد الأهلية الجبائية... قابلة للتحديث دون
إعادة كتابة الواجهات").

Confidence level of each rule is stated explicitly. Anything marked
UNVERIFIED must be confirmed against the primary legal text (CIDTA,
articles around 282 ter for IFU) or by a licensed Algerian accountant
before being relied on for a real declaration -- consistent with every
other legal/tax note already given throughout this project.
"""
from app.models.models import LegalForm, TaxRegime

# CONFIRMED by multiple independent sources plus an official DGI document
# (see Phase-1 report): IFU is reserved for natural persons, professional
# civil companies ("sociétés civiles professionnelles") and cooperatives.
# Commercial companies can never use it, regardless of activity or turnover.
_COMMERCIAL_COMPANY_FORMS = {
    LegalForm.eurl, LegalForm.sarl, LegalForm.spa, LegalForm.snc, LegalForm.scs,
}


def allowed_regimes_for_legal_form(legal_form: LegalForm) -> set[TaxRegime]:
    if legal_form in _COMMERCIAL_COMPANY_FORMS:
        return {TaxRegime.reel}
    # natural_person, civil_company, cooperative: all three regimes are
    # structurally possible for these legal forms; which one actually
    # applies further depends on turnover and the specific activity
    # (UNVERIFIED in full detail -- see the Phase-1 report's note on the
    # IFU-excluded-activities list and on BNC vs IFU for liberal professions).
    return {TaxRegime.ifu, TaxRegime.bnc_simplifie, TaxRegime.reel}


def check_eligibility(legal_form: LegalForm, tax_regime: TaxRegime) -> tuple[bool, str | None]:
    """Returns (ok, error_message). error_message is Arabic, ready to show the user."""
    allowed = allowed_regimes_for_legal_form(legal_form)
    if tax_regime not in allowed:
        allowed_names = "، ".join(r.value for r in allowed)
        return False, (
            f"الشكل القانوني \u00ab{legal_form.value}\u00bb لا يسمح باختيار النظام الضريبي "
            f"\u00ab{tax_regime.value}\u00bb. الأنظمة المسموحة لهذا الشكل: {allowed_names}."
        )
    return True, None
