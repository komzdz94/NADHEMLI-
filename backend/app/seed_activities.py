"""
Seeds the activities table from the official ANAE auto-entrepreneur taxonomy
(https://activities.anae.dz/), fetched directly on 2026-12-04.

This is real, cited, two-level data (8 domains -> 110 categories), all with
official codes. It is marked verified=True because it was read directly from
the primary official source, unlike hand-written legal/tax lists elsewhere
in this project that still need expert review.

Run:  PYTHONPATH=. python3 app/seed_activities.py
"""
from app.core.database import SessionLocal
from app.models.models import Activity

SOURCE = "activities.anae.dz (fetched 2026-12-04)"

DOMAINS = {
    "010000": ("Conseil, Expertise et formation", "الاستشارة و الخبرة و التكوين"),
    "020000": ("Services numériques et activités connexes", "الخدمات الرقمية والأنشطة ذات الصلة"),
    "030000": ("Services à la personne", "الخدمات الموجهة للأشخاص"),
    "040000": ("Prestations à domicile", "الخدمات المنزلية"),
    "050000": ("Services de loisirs et de récréation", "خدمات الترفيه والتسلية"),
    "060000": ("Services aux entreprises", "الخدمات الموجهة للمؤسسات"),
    "070000": ("Services culturels, de communication et d'audiovisuel", "الخدمات الثقافية والاتصال والسمعي البصري"),
    "080000": ("L'activité de micro-importation", "نشاط الاستيراد المصغر"),
}

# (code, domain_code, name_fr, name_ar)
CATEGORIES = [
    ("010100","010000","Conseil en organisation et management d'entreprise","الاستشارة في تنظيم وادارة المؤسسة"),
    ("010200","010000","Études et prospectives socio-économiques","الدراسات والاستشراف الاجتماعي الاقتصادي"),
    ("010300","010000","Conduite d'enquêtes","قيادة التحقيقات"),
    ("010400","010000","Ingénierie et assistance technique en agriculture et environnement","الهندسة والمساعدة التقنية في مجال الزراعة والبيئة"),
    ("010500","010000","Conduite de centrale électrique","قيادة محطة كهربائية"),
    ("010600","010000","Montage réseaux électriques et télécoms","تركيب الشبكات الكهربائية والاتصالات"),
    ("010700","010000","Études et recherche géologique","دراسات وأبحاث جيولوجية"),
    ("010800","010000","Relation publique et communication","العلاقات العامة والاتصالات"),
    ("010900","010000","Étude et analyse financières","الدراسة والتحليل المالي"),
    ("011000","010000","Information géographique","المعلومة الجغرافية"),
    ("011100","010000","Information météorologique","معلومات الأرصاد الجوية"),
    ("011200","010000","Formations et Conseils Techniques et Industriels","تكوين واستشارة تقنية وصناعية"),
    ("011300","010000","Services de Santé et Bien-être","خدمات الصحة والعناية"),

    ("020100","020000","Développement informatique","التطوير المعلوماتي"),
    ("020200","020000","Design et création numérique","التصميم والإبداع الرقمي"),
    ("020300","020000","Marketing numérique","التسويق الرقمي"),
    ("020400","020000","Gestion de projet et analyse de données","إدارة المشاريع وتحليل البيانات"),
    ("020500","020000","Services clients et support","خدمات العملاء والدعم"),
    ("020600","020000","Technologies émergentes","التكنولوجيا الناشئة"),
    ("020700","020000","Intelligence artificielle","الذكاء الاصطناعي"),
    ("020800","020000","Big data","البيانات الضخمة"),
    ("020900","020000","Cybersécurité","الأمن الإلكتروني"),
    ("021000","020000","Cloud computing","الحوسبة السحابية"),
    ("021100","020000","Services relatifs à l'E-commerce","الخدمات المتعلقة بالتجارة الالكترونية"),
    ("021200","020000","Éducation en ligne","التعليم عبر الإنترنت"),
    ("021300","020000","Conseil et maîtrise d'ouvrage en systèmes d'information","الاستشارة والإشراف على مشاريع الأنظمة المعلوماتية"),
    ("021400","020000","Expertise et support technique en systèmes d'information","الخبرة والدعم التقني في الأنظمة المعلوماتية"),
    ("021500","020000","Études et développement de réseaux de télécoms","دراسات وتطوير شبكات الاتصالات"),
    ("021600","020000","Études et développement informatique","الدراسات والتطوير المعلوماتي"),
    ("021700","020000","Gestion et exploitation de systèmes d'information","تسيير وتشغيل الانظمة المعلوماتية"),
    ("021800","020000","Administration de systèmes d'information","إدارة الانظمة المعلوماتية"),
    ("021900","020000","Activités connexes","أنشطة ذات صلة"),

    ("030100","030000","Garde d'enfants à domicile","رعاية الأطفال في المنزل"),
    ("030200","030000","Aide à domicile pour les personnes âgées ou handicapées","المساعدة المنزلية لكبار السن أو المعاقين"),
    ("030300","030000","Assistance aux personnes en perte d'autonomie","مساعدة الأشخاص الذين فقدوا استقلاليتهم"),
    ("030400","030000","Préparation de repas à domicile","تحضير الوجبات في المنزل"),
    ("030500","030000","Aide aux devoirs et soutien scolaire à domicile","المساعدة في الواجبات المنزلية والدعم الأكاديمي في المنزل"),
    ("030600","030000","Accompagnement des personnes dans leurs déplacements","مرافقة الأفراد أثناء تنقلهم"),
    ("030700","030000","Services de jardinage et d'entretien paysager","خدمات البستنة وصيانة الحدائق"),
    ("030800","030000","Coaching sportif et de bien-être","توجيه رياضي ولياقة بدنية"),
    ("030900","030000","Services de Confort et de Soins à Domicile","خدمات الرعاية والراحة المنزلية"),
    ("031000","030000","Services animaliers domestiques","خدمات خاصة بالحيوانات الأليفة"),

    ("040100","040000","Maintenance informatique et bureautique","صيانة أجهزة الإعلام الآلي والمكتبية"),
    ("040200","040000","Réparation d'appareils électrodomestiques","تصليح الأجهزة الكهرو منزلية"),
    ("040300","040000","Assistance maison","المساعدة المنزلية"),

    ("050100","050000","Organisation événementielle","تنظيم التظاهرات"),
    ("050200","050000","Conception de contenus multimédias","تصميم محتوى الوسائط المتعددة"),
    ("050300","050000","Activités de loisirs","أنشطة ترفيهية"),

    ("060100","060000","Management et ingénierie d'affaires","إدارة وهندسة الأعمال"),
    ("060200","060000","Assistance et support technique client","المساعدة والدعم التقني للزبون"),
    ("060300","060000","Études recherche et développement en industrie","التأطير في الدراسات، البحوث والتطوير الصناعي"),
    ("060400","060000","Conception de produits électriques et électroniques","تصميم المنتجات الكهربائية والإلكترونية"),
    ("060500","060000","Conception et dessin produits mécaniques","تصميم ورسم المنتوجات الميكانيكية"),
    ("060600","060000","Design industriel","التصميم الصناعي"),
    ("060700","060000","Hygiène Sécurité Environnement-HSE industriels","النظافة، السلامة و المحيط الصناعي"),
    ("060800","060000","Contrôle de conformité technique d'équipements et installations","مراقبة المطابقة التقنية للتجهيزات والتركيبات"),
    ("060900","060000","Méthode en production industrielle","طريقة في الإنتاج الصناعي"),
    ("061000","060000","Gestion de production Industrielle","تسيير الإنتاج الصناعي"),
    ("061100","060000","Management et ingénierie qualité industrielle","إدارة وهندسة النوعية الصناعية"),
    ("061200","060000","Analyse qualité de produits industriels","تحليل نوعية المنتوجات الصناعية"),
    ("061300","060000","Analyse qualité en mécanique et travail des métaux","تحليل النوعية في الميكانيكا وعمل المعادن"),
    ("061400","060000","Contrôle essai qualité électricité et électronique","مراقبة تجارب نوعية الكهرباء والإلكترونيك"),
    ("061500","060000","Bobinage électrique","التلفيف الكهربائي"),
    ("061600","060000","Câblage électrique et électromécanique","التوصيل الكهربائي والكهروميكانيكي بالأسلاك"),
    ("061700","060000","Conduite d'installation de production électrique, électronique","قيادة تركيب الإنتاج الكهربائي والإلكتروني"),
    ("061800","060000","Montage de produits électriques et électroniques","تركيب منتجات كهربائية وإلكترونية"),
    ("061900","060000","Ajustage, montage, fabrication de produits mécaniques","تعديل، تركيب، و تصنيع المنتجات الميكانيكية"),
    ("062000","060000","Montage et assemblage mécanique","التجميع والتركيب الميكانيكي"),
    ("062100","060000","Conduite d'équipements d'usinage mécanique","قيادة تجهيزات الصناعة الميكانيكية"),
    ("062200","060000","Conduite d'équipements de découpage de métaux","تشغيل معدات قطع المعادن"),
    ("062300","060000","Conduite d'installations de production de métaux à chaud","قيادة تجهيزات الإنتاج المعادن بالحرارة"),
    ("062400","060000","Fabrication de moules en fonderie","صنع قوالب صهر المعادن"),
    ("062500","060000","Soudage","التلحيم"),
    ("062600","060000","Réalisation de structures métalliques","إنجاز الهياكل المعدنية"),
    ("062700","060000","Réalisation et montage en tuyauterie","إنجاز وتركيب الأنابيب"),
    ("062800","060000","Management et ingénierie de maintenance industrielle","تسيير وهندسة الصيانة الصناعية"),
    ("062900","060000","Installation et maintenance d'ascenseurs","تركيب وصيانة المصاعد"),
    ("063000","060000","Installation et maintenance de distributeurs automatiques","تركيب وصيانة الموزعين الآليين"),
    ("063100","060000","Installation et maintenance d'équipements industriels","تركيب وصيانة التجهيزات الصناعية"),
    ("063200","060000","Installation et maintenance électronique","التركيب والصيانة الإلكترونية"),
    ("063300","060000","Installation et maintenance en froid, conditionnement d'air","التركيب والصيانة في التبريد، تكييف الهواء"),
    ("063400","060000","Installation et maintenance réseau télécoms et courants faibles","تركيب وصيانة شبكة الاتصالات والتيارات المنخفضة"),
    ("063500","060000","Installation et maintenance de chauffages industriels","تركيب وصيانة أجهزة التدفئة الصناعية"),
    ("063600","060000","Maintenance électrique","الصيانة الكهربائية"),
    ("063700","060000","Assistant en ressources humaines","المساعدة في الموارد البشرية"),
    ("063800","060000","Services Techniques et Industriels","الخدمات التقنية والصناعية"),

    ("070100","070000","Ecriture d'ouvrages, de livres","تأليف الأعمال الأدبية و الكتب"),
    ("070200","070000","Production spectacle, cinéma et audiovisuelle","إنتاج العروض، السينما والسمعي البصري"),
    ("070300","070000","Mise en scène de spectacles vivants","إخراج العروض الحية"),
    ("070400","070000","Réalisation cinématographique et audiovisuelle","الإخراج السينمائي والسمعي البصري"),
    ("070500","070000","Promotion d'artistes","ترقية الفنانين"),
    ("070600","070000","Musique et chant","الموسيقى والغناء"),
    ("070700","070000","Arts dramatiques et visuels","الفنون الدرامية والبصرية"),
    ("070800","070000","Mannequinat et pose artistique","عرض الأزياء والظهور الفني"),
    ("070900","070000","Présentation de spectacles ou d'émissions","تقديم العروض او الحصص"),
    ("071000","070000","Coiffure et maquillage spectacle","الحلاقة وماكياج العروض"),
    ("071100","070000","Costume et habillage spectacle","أزياء وألبسة العروض"),
    ("071200","070000","Décor et accessoires spectacle","ديكور وإكسسوارات العروض"),
    ("071300","070000","Régie générale","إدارة وتسيير العروض"),
    ("071400","070000","Éclairage spectacle","اضاءة العروض"),
    ("071500","070000","Image cinématographique et télévisuelle","الصورة السينمائية والتليفزيونية"),
    ("071600","070000","Prise de son et sonorisation","التقاط الصوت والبث الصوتي"),
    ("071700","070000","Machinerie spectacle","آلات العرض"),
    ("071800","070000","Montage et post-production","التركيب ومرحلة ما بعد الانتاج (المونتاج)"),
    ("071900","070000","Réalisation de produits multimédias","إنجاز مواد إعلامية"),
    ("072000","070000","Projection cinématographique","العرض السينمائي"),
    ("072100","070000","Photographie","التصوير"),
    ("072200","070000","Prépresse","ما قبل الطباعة"),
    ("072300","070000","Art et Patrimoine","فن وتراث"),

    ("080100","080000","L'activité de micro-importation","نشاط الاستيراد المصغر"),
]


def run():
    db = SessionLocal()
    try:
        existing = {a.code for a in db.query(Activity.code).filter(Activity.source == SOURCE)}
        added = 0
        for code, domain_code, name_fr, name_ar in CATEGORIES:
            if code in existing:
                continue
            domain_fr, domain_ar = DOMAINS[domain_code]
            db.add(Activity(
                code=code,
                activity_kind="auto_entrepreneur",
                domain=f"{domain_code} {domain_ar} / {domain_fr}",
                category=name_ar,
                subcategory=None,
                name_ar=name_ar,
                name_fr=name_fr,
                name_en=None,
                applicable_regimes=["ifu"],
                source=SOURCE,
                verified=True,
            ))
            added += 1
        db.commit()
        print(f"Seeded {added} activities ({len(CATEGORIES)} total in source list, "
              f"{len(CATEGORIES) - added} already present).")
    finally:
        db.close()


if __name__ == "__main__":
    run()
