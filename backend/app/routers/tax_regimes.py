from fastapi import APIRouter
from app.models.models import LegalForm, TaxRegime
from app.core.eligibility import allowed_regimes_for_legal_form

router = APIRouter(prefix="/tax-regimes", tags=["tax-regimes"])

# Arabic labels kept here (not in the frontend) so they stay in sync with the
# single source of truth for which regimes/forms exist.
_REGIME_LABELS = {
    TaxRegime.ifu: "الضريبة الجزافية الوحيدة (IFU)",
    TaxRegime.bnc_simplifie: "النظام الحقيقي المبسط للمهن غير التجارية (BNC)",
    TaxRegime.reel: "النظام الحقيقي",
}
_LEGAL_FORM_LABELS = {
    LegalForm.natural_person: "شخص طبيعي",
    LegalForm.eurl: "EURL",
    LegalForm.sarl: "SARL",
    LegalForm.spa: "SPA",
    LegalForm.snc: "SNC",
    LegalForm.scs: "SCS",
    LegalForm.civil_company: "شركة مدنية مهنية",
    LegalForm.cooperative: "تعاونية",
}


@router.get("")
def list_tax_regimes():
    return [{"value": r.value, "label": _REGIME_LABELS[r]} for r in TaxRegime]


@router.get("/legal-forms")
def list_legal_forms():
    """Every legal form, with the regimes each one is actually allowed to pick --
    lets the frontend hide incompatible options instead of hardcoding the rule."""
    return [
        {
            "value": lf.value,
            "label": _LEGAL_FORM_LABELS[lf],
            "allowed_regimes": sorted(r.value for r in allowed_regimes_for_legal_form(lf)),
        }
        for lf in LegalForm
    ]
