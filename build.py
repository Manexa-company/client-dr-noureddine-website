#!/usr/bin/env python3
"""
Builds the two pages of the site from ONE source.

  facts  -> site.config.json   (name, phones, address, hours, links...)
  copy   -> COPY dict below    (the wording of each section, AR + FR)

Run:  python3 build.py
Output: index.html (Arabic, RTL), fr/index.html (French, LTR), sitemap.xml,
        robots.txt, and the "Waiting for client" list inside README.md.
No dependencies: Python 3.8+ standard library only.
"""
import datetime
import hashlib
import html
import json
import pathlib
import re
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent
CFG = json.loads((ROOT / "site.config.json").read_text(encoding="utf-8"))
YEAR = datetime.date.today().year
SITE = CFG["site_url"].rstrip("/")


def ver(path):
    """Short content hash so browsers re-download CSS/JS whenever they change."""
    return hashlib.md5((ROOT / path).read_bytes()).hexdigest()[:8]


def e(s):
    return html.escape(str(s), quote=True)


# --------------------------------------------------------------------------
# Copy (wording). Facts never live here: they come from CFG.
# --------------------------------------------------------------------------
COPY = {
    "ar": {
        "dir": "rtl",
        "title": "مركز تصحيح السمع في برج بوعريريج | فحص السمع وأجهزة السمع",
        "description": "مركز تصحيح السمع في برج بوعريريج، مقابل مصحة بهلولي: فحص السمع، أجهزة سمع طبية حديثة، ضبط ومتابعة. احجز فحصك على واتساب.",
        "og_locale": "ar_DZ",
        "skip": "تخطّى إلى المحتوى",
        "switch_label": "FR",
        "switch_aria": "Version française",
        "wa_aria": "راسلنا على واتساب",
        "nav": [("signs", "العلامات"), ("journey", "خدماتنا"), ("aids", "الأجهزة"), ("doctor", "المختص"), ("faq", "أسئلة"), ("contact", "العنوان")],
        "todo": "TODO · قيد التأكيد",
        "hero_kicker": "مركز تصحيح السمع · برج بوعريريج",
        "h1a": "اسمع مليح…",
        "h1b": "وعيش مليح.",
        "hero_text": "فحص دقيق للسمع، أجهزة سمع طبية حديثة، ومتابعة حتى ترتاح. نرافقوك خطوة بخطوة.",
        "btn_wa": "احجز فحصك على واتساب",
        "btn_call": "اتصل بنا",
        "bubble_label": "هكذا تبدأ… رسالة وحدة:",
        "ph_hero": "صورة: الدكتور تومي في المركز / غرفة الفحص",
        "hero_tag": "معاك ومع الوالدين، خطوة بخطوة",
        "illu_note": "صورة توضيحية",
        "hero_illu": "رسم توضيحي: بنت تحجز فحص السمع لباباها على واتساب",
        "shop_caption": "مركزنا · مقابل مصحة بهلولي",
        "shop_contact": "هكذا تبان واجهة المركز، باش تعرفوها بسهولة.",
        "signs_kicker": "العلامات",
        "signs_title": "تلاحظ هاذ العلامات عندك ولا عند الوالدين؟",
        "signs": [
            ("repeat", "تطلب من الناس يعاودو الكلام بزاف"),
            ("tv", "ترفع صوت التلفزيون أكثر من العادة"),
            ("noise", "يصعاب عليك تفهم الهدرة وسط الحس"),
            ("mobile", "المكالمات في التيليفون ولّات تتعب"),
        ],
        "signs_close": "ضعف السمع شائع ويتصلّح. أول خطوة: فحص بسيط.",
        "signs_cta": "احجز فحصك",
        "journey_kicker": "خدماتنا",
        "journey_title": "من أول فحص… حتى ترجع تسمع مليح",
        "steps": [
            ("ear", "تقييم السمع الشامل", "فحص دقيق يعرّفنا بالضبط على حالة سمعك."),
            ("chat", "استشارة متخصصة", "نشرحولك النتيجة بالواضح، وتختار الحل المناسب بلا ضغط."),
            ("aid", "بيع وتركيب أجهزة السمع الطبية", "أجهزة حديثة تتناسب مع سمعك وطريقة عيشك."),
            ("sliders", "الضبط والمتابعة", "نضبطو الجهاز معاك ونتابعوك حتى ترتاح."),
        ],
        "step_word": "الخطوة",
        "aids_kicker": "أجهزة السمع",
        "aids_title": "أجهزة السمع اليوم… ماشي كيما تتخيّل",
        "features": {
            "discreet": ("eye", "صغيرة وما تبانش", "وراء الودن ولا داخل الودن، تقريباً حتى واحد ما يشوفها."),
            "rechargeable": ("battery", "تتشحن", "تحطها الليل في الشارجور وتصبح واجدة، بلا بيلات."),
            "smart": ("spark", "ذكية", "تفرّق بين الهدرة والحس باش تسمع الكلام واضح."),
            "custom": ("target", "على قد ودنك", "تتضبط على حسب سمعك أنت."),
        },
        "aids_line": "واش من جهاز يصلحلك؟ الفحص هو اللي يقول.",
        "ph_devices": "صورة: أجهزة حقيقية في اليد، بجانب قطعة نقدية",
        "doctor_kicker": "المختص",
        "doctor_title": "الدكتور تومي نورالدين",
        "doctor_default": "مختص في تصحيح السمع وتركيب المعينات السمعية.",
        "doctor_todo": "الشهادات، سنوات الخبرة، وكلمة شخصية قصيرة",
        "ph_doctor": "صورة: بورتريه الدكتور في المركز (مئزر أبيض)",
        "faq_kicker": "أسئلة متكررة",
        "faq_title": "الأسئلة اللي تتعاود بزاف",
        "faq_q": [
            "شحال يسوى فحص السمع؟",
            "واش CNAS تعوّض أجهزة السمع؟",
            "شحال ياخذ الفحص من وقت؟",
            "واش لازم نجيب معايا؟",
            "لازم موعد ولا نجي مباشرة؟",
            "واش عندكم فروع في ولايات أخرى؟",
        ],
        "faq_fallback": [
            "نعطيوك السعر بالتفصيل على واتساب ولا في التيليفون.",
            "اسألنا على واتساب ونشرحولك واش يخص حالتك.",
            "نقولولك المدة بالضبط كي تحجز موعدك.",
            "نقولولك واش تجيب معاك كي تحجز موعدك.",
            "ننصحوك تبعثلنا على واتساب ولا تتصل قبل ما تجي، باش نستقبلوك في الوقت المناسب.",
            "عندنا شبكة فروع في عدة ولايات. اسألنا على واتساب على أقرب مركز ليك.",
        ],
        "faq_wilayas_yes": "نعم، خدماتنا متوفرة في: ",
        "faq_more": "عندك سؤال آخر؟ ابعثهولنا على واتساب.",
        "contact_kicker": "العنوان",
        "contact_title": "زورونا في برج بوعريريج",
        "lbl_where": "وين",
        "lbl_address_todo": "العنوان الكامل",
        "lbl_hours": "مواعيد العمل",
        "hours_todo": "اتصل بنا قبل ما تجي.",
        "closed": "مغلق",
        "lbl_phones": "الهاتف",
        "phones_hint": "اضغط على الرقم باش تتصل مباشرة.",
        "btn_directions": "الطريق على Google Maps",
        "directions_todo": "رابط Google Business",
        "map_title": "الخريطة",
        "map_btn": "اعرض الخريطة هنا",
        "map_note": "الخريطة ما تتحمّلش حتى تضغط، باش ما تخسرش الإنترنت.",
        "wilayas_line": "خدماتنا متوفرة في عدة ولايات",
        "wilayas_todo": "قائمة الولايات",
        "cta_text": "السمع يتصلّح… والقعدة ترجع كيما كانت.",
        "cta_btn": "ابعثلنا «فحص» على واتساب",
        "cta_or": "ولا اتصل بنا:",
        "footer_privacy": "موقع بلا كوكيز وبلا تتبّع.",
        "footer_social": "تابعونا",
        "fb": "فيسبوك",
        "ig": "إنستغرام",
    },
    "fr": {
        "dir": "ltr",
        "title": "Centre de correction auditive à Bordj Bou Arreridj | Bilan auditif et aides auditives",
        "description": "Centre de correction auditive à Bordj Bou Arreridj, face à la clinique Bahloul : bilan auditif, aides auditives modernes, réglages et suivi.",
        "og_locale": "fr_DZ",
        "skip": "Aller au contenu",
        "switch_label": "ع",
        "switch_aria": "النسخة العربية",
        "wa_aria": "Nous écrire sur WhatsApp",
        "nav": [("signs", "Les signes"), ("journey", "Services"), ("aids", "Appareils"), ("doctor", "Spécialiste"), ("faq", "Questions"), ("contact", "Contact")],
        "todo": "TODO · à confirmer",
        "hero_kicker": "Centre de correction auditive · Bordj Bou Arreridj",
        "h1a": "Mieux entendre,",
        "h1b": "mieux vivre.",
        "hero_text": "Bilan auditif précis, aides auditives médicales modernes et suivi jusqu'à votre confort. Nous vous accompagnons à chaque étape.",
        "btn_wa": "Prendre rendez-vous sur WhatsApp",
        "btn_call": "Appeler",
        "bubble_label": "Tout commence par un message :",
        "ph_hero": "Photo : Dr Toumi au centre / cabine de test",
        "hero_tag": "Pour vous et vos parents, pas à pas",
        "illu_note": "Image d'illustration",
        "hero_illu": "Illustration : une fille réserve un bilan auditif pour son père sur WhatsApp",
        "shop_caption": "Notre centre · face à la clinique Bahloul",
        "shop_contact": "Voici notre façade, pour nous reconnaître facilement.",
        "signs_kicker": "Les signes",
        "signs_title": "Vous reconnaissez ces signes, chez vous ou chez un parent ?",
        "signs": [
            ("repeat", "Vous faites souvent répéter"),
            ("tv", "Vous montez le son de la télé"),
            ("noise", "Vous suivez mal une conversation dans le bruit"),
            ("mobile", "Le téléphone devient fatigant"),
        ],
        "signs_close": "La perte auditive est fréquente et se corrige. Première étape : un simple bilan.",
        "signs_cta": "Réserver mon bilan",
        "journey_kicker": "Nos services",
        "journey_title": "Du premier bilan… jusqu'à bien entendre",
        "steps": [
            ("ear", "Bilan auditif complet", "Un examen précis pour connaître l'état exact de votre audition."),
            ("chat", "Consultation spécialisée", "Nous vous expliquons clairement les résultats et vous choisissez la solution adaptée, sans pression."),
            ("aid", "Vente et adaptation d'aides auditives", "Des appareils modernes adaptés à votre audition et à votre quotidien."),
            ("sliders", "Réglages et suivi", "Nous réglons l'appareil avec vous et assurons le suivi jusqu'à votre confort."),
        ],
        "step_word": "Étape",
        "aids_kicker": "Aides auditives",
        "aids_title": "Les aides auditives d'aujourd'hui… pas comme vous l'imaginez",
        "features": {
            "discreet": ("eye", "Discrètes", "Derrière ou dans l'oreille, presque invisibles."),
            "rechargeable": ("battery", "Rechargeables", "Rechargées la nuit, prêtes le matin, sans piles."),
            "smart": ("spark", "Intelligentes", "Elles distinguent la parole du bruit pour une écoute plus claire."),
            "custom": ("target", "Sur mesure", "Réglées selon votre audition."),
        },
        "aids_line": "Quel appareil vous convient ? C'est le bilan qui le dira.",
        "ph_devices": "Photo : vrais appareils dans la main, à côté d'une pièce",
        "doctor_kicker": "Le spécialiste",
        "doctor_title": "Dr Toumi Noureddine",
        "doctor_default": "Spécialiste en correction auditive et en adaptation d'aides auditives.",
        "doctor_todo": "diplômes, années d'expérience, courte phrase personnelle",
        "ph_doctor": "Photo : portrait du docteur au centre (blouse blanche)",
        "faq_kicker": "Questions fréquentes",
        "faq_title": "Vos questions, nos réponses",
        "faq_q": [
            "Combien coûte le bilan auditif ?",
            "La CNAS rembourse-t-elle les aides auditives ?",
            "Combien de temps dure le bilan ?",
            "Que dois-je apporter ?",
            "Faut-il un rendez-vous ?",
            "Avez-vous d'autres centres en Algérie ?",
        ],
        "faq_fallback": [
            "Nous vous communiquons le tarif sur WhatsApp ou par téléphone.",
            "Posez-nous la question sur WhatsApp, nous vous expliquerons ce qui s'applique à votre cas.",
            "Nous vous indiquons la durée exacte lors de la prise de rendez-vous.",
            "Nous vous le précisons lors de la prise de rendez-vous.",
            "Nous vous conseillons d'écrire sur WhatsApp ou d'appeler avant de venir, pour vous recevoir dans de bonnes conditions.",
            "Oui, notre réseau couvre plusieurs wilayas. Écrivez-nous sur WhatsApp pour connaître le centre le plus proche.",
        ],
        "faq_wilayas_yes": "Oui, nos services sont disponibles à : ",
        "faq_more": "Une autre question ? Envoyez-la-nous sur WhatsApp.",
        "contact_kicker": "Nous trouver",
        "contact_title": "Venez nous voir à Bordj Bou Arreridj",
        "lbl_where": "Adresse",
        "lbl_address_todo": "adresse complète",
        "lbl_hours": "Horaires",
        "hours_todo": "Appelez-nous avant de venir.",
        "closed": "Fermé",
        "lbl_phones": "Téléphone",
        "phones_hint": "Touchez un numéro pour appeler directement.",
        "btn_directions": "Itinéraire sur Google Maps",
        "directions_todo": "lien Google Business",
        "map_title": "Carte",
        "map_btn": "Afficher la carte ici",
        "map_note": "La carte ne se charge que si vous appuyez, pour économiser vos données.",
        "wilayas_line": "Nos services sont disponibles dans plusieurs wilayas",
        "wilayas_todo": "liste des wilayas",
        "cta_text": "L'audition se corrige… et les moments en famille reviennent.",
        "cta_btn": "Écrivez « Bilan » sur WhatsApp",
        "cta_or": "Ou appelez-nous :",
        "footer_privacy": "Site sans cookies ni traceurs.",
        "footer_social": "Suivez-nous",
        "fb": "Facebook",
        "ig": "Instagram",
    },
}

# --------------------------------------------------------------------------
# Icons: thin stroke SVG, inline (no extra requests)
# --------------------------------------------------------------------------
ICONS = {
    "phone": '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/>',
    "pin": '<path d="M12 21s-7-6.1-7-11.5a7 7 0 0 1 14 0C19 14.9 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "map": '<path d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2-6-2z"/><path d="M9 4v14M15 6v14"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "repeat": '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20.5l1.4-4.9A8 8 0 1 1 21 12z"/><path d="M10.4 9.6a2 2 0 1 1 2.7 1.9c-.7.3-1.1.8-1.1 1.5v.3"/><path d="M12 15.8v.1"/>',
    "tv": '<rect x="3" y="6" width="18" height="12" rx="2.5"/><path d="M8 21h8M9 2.5 12 6l3-3.5M9 10.5v3M12 9v6M15 10.5v3"/>',
    "noise": '<path d="M14 9A5 5 0 1 0 4.8 11.8L4 15l3-1a5 5 0 0 0 7-5z"/><path d="M10.2 15.6A5 5 0 0 0 17 18l3 1-.8-3.2A5 5 0 0 0 16 8.6"/>',
    "mobile": '<rect x="7" y="2.5" width="10" height="19" rx="2.5"/><path d="M11 18h2M20.5 9a4.5 4.5 0 0 1 0 6M3.5 9a4.5 4.5 0 0 0 0 6"/>',
    "ear": '<path d="M6 9.5a6 6 0 1 1 12 0c0 3.2-2.2 4.2-3.1 5.3-.8 1-.9 2-.9 2.7a3.5 3.5 0 0 1-6.6 1.6"/><path d="M9.2 9.5a2.8 2.8 0 0 1 5.6 0c0 1.6-1.6 2-1.6 3.4"/>',
    "chat": '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20.5l1.4-4.9A8 8 0 1 1 21 12z"/><path d="M8.5 12h.01M12 12h.01M15.5 12h.01"/>',
    "aid": '<path d="M10 9.5V8a5 5 0 0 1 10 0v1.5a5 5 0 0 1-5 5h-1"/><path d="M14 14.5c0 3.5-2.2 5.8-5.5 6.5"/><circle cx="6.5" cy="20.5" r="1.5"/><path d="M15 6.5v3"/>',
    "sliders": '<path d="M4 6h10M18 6h2M4 12h4M12 12h8M4 18h12"/><circle cx="16" cy="6" r="2"/><circle cx="10" cy="12" r="2"/><circle cx="18" cy="18" r="2"/>',
    "eye": '<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z"/><circle cx="12" cy="12" r="3"/><path d="m4 4 16 16"/>',
    "battery": '<rect x="2.5" y="7" width="16.5" height="10" rx="2.5"/><path d="M22 10.5v3M11.5 9 9.5 12h3l-2 3"/>',
    "spark": '<path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M5.6 18.4l2.1-2.1M16.3 7.7l2.1-2.1"/><circle cx="12" cy="12" r="3"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.2"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "camera": '<path d="M4 8h3l2-3h6l2 3h3a1 1 0 0 1 1 1v10a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V9a1 1 0 0 1 1-1z"/><circle cx="12" cy="13.5" r="3.5"/>',
    "fb": '<path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/>',
    "ig": '<rect x="2.5" y="2.5" width="19" height="19" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.5 6.5h.01"/>',
    "heart": '<path d="M12 20s-7.5-4.6-9.2-9.4C1.6 7.2 3.8 4 7.1 4c2 0 3.6 1.1 4.9 3 1.3-1.9 2.9-3 4.9-3 3.3 0 5.5 3.2 4.3 6.6C19.5 15.4 12 20 12 20z"/>',
    "checks": '<path d="m2 13 4 4 8-10M10.5 15.5 12 17l8-10"/>',
}
WA_PATH = ('M17.47 14.38c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.08-.3-.15-1.26-.46-2.39-1.48-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.6.13-.14.3-.35.45-.52.15-.18.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.2-.24-.59-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48s1.07 2.88 1.21 3.07c.15.2 2.1 3.2 5.08 4.49.71.3 1.26.49 1.7.63.71.22 1.36.19 1.87.12.57-.09 1.76-.72 2-1.41.25-.7.25-1.29.18-1.41-.08-.13-.27-.2-.57-.35zM12.05 21.79h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.86 9.86 0 0 1-1.51-5.26c0-5.45 4.44-9.88 9.89-9.88a9.83 9.83 0 0 1 9.88 9.89c0 5.45-4.44 9.88-9.88 9.88zm8.41-18.3A11.82 11.82 0 0 0 12.05 0C5.5 0 .16 5.34.16 11.89c0 2.1.55 4.14 1.59 5.95L.06 24l6.3-1.65a11.88 11.88 0 0 0 5.68 1.45h.01c6.55 0 11.89-5.34 11.89-11.9a11.82 11.82 0 0 0-3.48-8.41z')
DIRECTIONAL = {"arrow"}

# Hero illustration (drawn, clearly an illustration: not presented as real staff or patients).
# A daughter books a hearing test on WhatsApp for her father, who wears a hearing aid.
HERO_SCENE = """<svg class="scene" viewBox="0 112 480 328" role="img" aria-label="{label}">
<defs><clipPath id="sc"><rect y="112" width="480" height="328" rx="28"/></clipPath></defs>
<g clip-path="url(#sc)">
  <rect width="480" height="440" fill="#DCEBE8"/>
  <g fill="none" stroke="#13857C" stroke-linecap="round" opacity=".14" stroke-width="16">
    <path d="M60 230 A190 190 0 1 0 270 45"/><path d="M120 228 A132 132 0 1 0 340 150"/>
  </g>
  <circle cx="440" cy="200" r="9" fill="#3DBFB1" opacity=".5"/>
  <circle cx="36" cy="200" r="6" fill="#13857C" opacity=".35"/>

  <!-- father -->
  <path d="M206 440 C206 368 246 336 322 336 C398 336 438 368 438 440 Z" fill="#17354A"/>
  <path d="M296 338 L322 372 L348 338 Z" fill="#FFFFFF"/>
  <path d="M296 338 L311 398 M348 338 L333 398" stroke="#0F2F3D" stroke-width="3" stroke-linecap="round"/>
  <rect x="306" y="300" width="32" height="44" rx="12" fill="#CF9573"/>
  <ellipse cx="322" cy="250" rx="54" ry="62" fill="#E5B08E"/>
  <ellipse cx="269" cy="258" rx="11" ry="17" fill="#DBA27F"/>
  <path d="M262 238 C256 246 256 262 262 270" stroke="#13857C" stroke-width="7" fill="none" stroke-linecap="round"/>
  <circle cx="264" cy="236" r="4.5" fill="#13857C"/>
  <path d="M268 256 C264 206 292 186 322 186 C354 186 380 206 376 256 C370 226 350 212 322 212 C294 212 274 226 268 256 Z" fill="#C9CFD2"/>
  <path d="M290 232 q12 -6 22 0 M332 232 q12 -6 22 0" stroke="#AEB6BA" stroke-width="5" fill="none" stroke-linecap="round"/>
  <circle cx="302" cy="250" r="14" fill="#FFFFFF" fill-opacity=".35" stroke="#0F2F3D" stroke-width="3"/>
  <circle cx="342" cy="250" r="14" fill="#FFFFFF" fill-opacity=".35" stroke="#0F2F3D" stroke-width="3"/>
  <path d="M316 250 h12" stroke="#0F2F3D" stroke-width="3"/>
  <circle cx="302" cy="251" r="3.6" fill="#0F2F3D"/><circle cx="342" cy="251" r="3.6" fill="#0F2F3D"/>
  <path d="M304 284 q18 -9 36 0 q-18 7 -36 0 Z" fill="#C9CFD2"/>
  <path d="M308 292 q14 11 28 0" stroke="#0F2F3D" stroke-width="3" fill="none" stroke-linecap="round"/>
  <circle cx="290" cy="276" r="8" fill="#E79C83" opacity=".35"/><circle cx="356" cy="276" r="8" fill="#E79C83" opacity=".35"/>

  <!-- sound waves reaching the hearing aid -->
  <g fill="none" stroke="#13857C" stroke-width="5" stroke-linecap="round">
    <path d="M244 238 a26 26 0 0 0 0 40" opacity=".9"/>
    <path d="M232 226 a42 42 0 0 0 0 64" opacity=".6"/>
    <path d="M220 214 a58 58 0 0 0 0 88" opacity=".35"/>
  </g>

  <!-- daughter -->
  <path d="M24 440 C24 372 68 346 130 346 C192 346 236 372 236 440 Z" fill="#13857C"/>
  <path d="M68 262 C68 196 98 172 132 172 C166 172 196 196 196 262 C196 316 176 350 132 364 C88 350 68 316 68 262 Z" fill="#F3F6F5"/>
  <path d="M68 262 C68 196 98 172 132 172 C166 172 196 196 196 262 C196 316 176 350 132 364 C88 350 68 316 68 262 Z" fill="none" stroke="#B9D9D3" stroke-width="3"/>
  <ellipse cx="134" cy="262" rx="40" ry="48" fill="#D9A07E"/>
  <path d="M94 250 C96 222 112 210 134 210 C156 210 172 222 174 250 C162 236 150 230 134 230 C118 230 106 236 94 250 Z" fill="#F3F6F5"/>
  <circle cx="122" cy="262" r="3.6" fill="#0F2F3D"/><circle cx="150" cy="262" r="3.6" fill="#0F2F3D"/>
  <path d="M116 250 q6 -4 12 0 M144 250 q6 -4 12 0" stroke="#5B3B2A" stroke-width="3" fill="none" stroke-linecap="round"/>
  <path d="M124 284 q12 10 24 0" stroke="#0F2F3D" stroke-width="3" fill="none" stroke-linecap="round"/>
  <circle cx="110" cy="278" r="7" fill="#E07F6B" opacity=".3"/><circle cx="160" cy="278" r="7" fill="#E07F6B" opacity=".3"/>
  <!-- phone with WhatsApp -->
  <g transform="rotate(-8 196 372)">
    <rect x="172" y="330" width="50" height="86" rx="10" fill="#0F2F3D"/>
    <rect x="177" y="338" width="40" height="66" rx="6" fill="#FFFFFF"/>
    <rect x="182" y="348" width="26" height="12" rx="5" fill="#D9FDD3"/>
    <rect x="186" y="366" width="26" height="12" rx="5" fill="#D9FDD3"/>
    <circle cx="197" cy="392" r="7" fill="#25D366"/>
  </g>
  <ellipse cx="186" cy="404" rx="17" ry="13" fill="#D9A07E"/>
</g>
</svg>"""


def icon(name, cls=""):
    c = "i" + (" i--dir" if name in DIRECTIONAL else "") + (" " + cls if cls else "")
    if name == "wa":
        return f'<svg class="{c} i--fill" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="{WA_PATH}"/></svg>'
    return f'<svg class="{c}" viewBox="0 0 24 24" aria-hidden="true" focusable="false">{ICONS[name]}</svg>'


LOGO_PATHS = (
    '<g fill="none" stroke-linecap="round" stroke-width="75">'
    '<path d="M92 462 A463 463 0 1 0 630 85" stroke="{a}"/>'
    '<path d="M231 456 A328 328 0 1 0 760 290" stroke="{b}"/>'
    '<path d="M366 475 A194 194 0 1 0 732 475" stroke="{a}"/>'
    '</g><circle cx="549" cy="378" r="75" fill="{b}"/>'
)


def logo(dark=False, cls="logo"):
    a, b = ("#FFFFFF", "#3DBFB1") if dark else ("#17354A", "#128C87")
    return f'<svg class="{cls}" viewBox="40 40 1012 1012" aria-hidden="true" focusable="false">{LOGO_PATHS.format(a=a, b=b)}</svg>'


def arcs(cls):
    """Large faint concentric arcs (decoration, from the logo)."""
    return (f'<svg class="arcs {cls}" viewBox="40 40 1012 1012" aria-hidden="true" focusable="false">'
            '<g fill="none" stroke-linecap="round" stroke-width="22" stroke="currentColor">'
            '<path d="M92 462 A463 463 0 1 0 630 85"/><path d="M231 456 A328 328 0 1 0 760 290"/>'
            '<path d="M366 475 A194 194 0 1 0 732 475"/></g></svg>')


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def todo_chip(L, what=""):
    if not CFG.get("show_todo_markers", True):
        return ""
    label = COPY[L]["todo"] + (f" : {what}" if what and L == "fr" else (f": {what}" if what else ""))
    return f'<span class="todo">{e(label)}</span>'


def confirm_chip(L, key, what=""):
    return todo_chip(L, what) if key in CFG.get("_confirm", {}) else ""


def val(key, L):
    return CFG.get(f"{key}_{L}")


def wa_link(L):
    msg = CFG[f"whatsapp_message_{L}"]
    return f"https://wa.me/{CFG['whatsapp_number']}?text={urllib.parse.quote(msg)}"


def tel(n):
    return "tel:" + re.sub(r"[^\d+]", "", n)


def ltr(s):
    return f'<span dir="ltr" class="nowrap">{e(s)}</span>'


def maps_query():
    return f"{CFG['landmark_fr'].replace('En face de la ', '')}, {CFG['city_fr']}"


def directions_url():
    if CFG.get("maps_url"):
        return CFG["maps_url"]
    return "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(maps_query())


def embed_url(L):
    g = CFG.get("geo")
    q = f"{g['lat']},{g['lng']}" if g else maps_query()
    return f"https://www.google.com/maps?q={urllib.parse.quote(q)}&z=16&hl={L}&output=embed"


def photo(key, L, label, ratio, eager=False, sizes="100vw"):
    """Real photo if set in config (photos.<key>), otherwise a labelled placeholder."""
    p = (CFG.get("photos") or {}).get(key)
    pre = "" if L == "ar" else "../"
    if p:
        f, ws = p["file"], p.get("widths", [640, 1280])
        load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
        avif = ""
        if all((ROOT / f"assets/img/{f}-{w}.avif").exists() for w in ws):
            avif = f'<source type="image/avif" srcset="{", ".join(f"{pre}assets/img/{f}-{w}.avif {w}w" for w in ws)}" sizes="{sizes}">'
        webp = ", ".join(f"{pre}assets/img/{f}-{w}.webp {w}w" for w in ws)
        return (f'<picture class="photo photo--{ratio}">{avif}'
                f'<img src="{pre}assets/img/{f}-{ws[-1]}.webp" srcset="{webp}" sizes="{sizes}" '
                f'width="{p["width"]}" height="{p["height"]}" alt="{e(p["alt_" + L])}" {load}></picture>')
    return (f'<div class="ph ph--{ratio}" role="img" aria-label="{e(label)}">{arcs("ph__arcs")}'
            f'<span class="ph__label">{icon("camera")}<span>{e(label)}</span></span>{todo_chip(L)}</div>')


# --------------------------------------------------------------------------
# JSON-LD (only confirmed / present fields)
# --------------------------------------------------------------------------
def json_ld(L, page_url):
    other = "fr" if L == "ar" else "ar"
    addr = {"@type": "PostalAddress", "addressLocality": CFG["city_fr"],
            "addressRegion": CFG["region_fr"], "addressCountry": CFG["country_code"]}
    if val("street_address", L):
        addr["streetAddress"] = val("street_address", L)
    if CFG.get("postal_code"):
        addr["postalCode"] = CFG["postal_code"]
    ld = {
        "@context": "https://schema.org",
        "@type": ["MedicalBusiness", "LocalBusiness"],
        "@id": SITE + "/#clinic",
        "name": CFG[f"name_{L}"],
        "alternateName": CFG[f"name_{other}"],
        "description": COPY[L]["description"],
        "url": page_url,
        "image": SITE + "/assets/img/og-image.png",
        "logo": SITE + "/assets/img/logo.svg",
        "telephone": CFG["call_number"],
        "address": addr,
        "knowsLanguage": ["ar", "fr"],
        "areaServed": [{"@type": "City", "name": CFG["city_fr"]}]
        + [{"@type": "AdministrativeArea", "name": w} for w in CFG.get("wilayas_fr") or []],
    }
    if CFG.get("geo"):
        ld["geo"] = {"@type": "GeoCoordinates", "latitude": CFG["geo"]["lat"], "longitude": CFG["geo"]["lng"]}
    if CFG.get("maps_url"):
        ld["hasMap"] = CFG["maps_url"]
    same = [u for u in (CFG.get("facebook_url"), CFG.get("instagram_url")) if u]
    if same:
        ld["sameAs"] = same
    if CFG.get("hours"):
        ld["openingHoursSpecification"] = [
            {"@type": "OpeningHoursSpecification", "dayOfWeek": h["days"], "opens": h["opens"], "closes": h["closes"]}
            for h in CFG["hours"] if not h.get("closed") and h.get("days")
        ]
    return json.dumps(ld, ensure_ascii=False, indent=2)


# --------------------------------------------------------------------------
# Page
# --------------------------------------------------------------------------
def render(L):
    c = COPY[L]
    other = "fr" if L == "ar" else "ar"
    pre = "" if L == "ar" else "../"
    page_url = SITE + ("/" if L == "ar" else "/fr/")
    other_href = "fr/" if L == "ar" else "../"
    name = CFG[f"name_{L}"]
    name_a, _, name_b = name.partition(" – ")
    wa = wa_link(L)
    call = tel(CFG["call_number"])
    landmark_line = f'{CFG["landmark_" + L]}، {CFG["city_" + L]}' if L == "ar" else f'{CFG["landmark_" + L]}, {CFG["city_" + L]}'
    fonts = ["plex-arabic-400", "plex-arabic-700"] if L == "ar" else ["plex-sans-400", "plex-sans-700"]
    preload = "\n".join(f'<link rel="preload" href="{pre}assets/fonts/{f}.woff2" as="font" type="font/woff2" crossorigin>' for f in fonts)

    # ---- header
    nav = "".join(f'<li><a href="#{a}">{e(t)}</a></li>' for a, t in c["nav"])
    header = f'''
<a class="skip" href="#main">{e(c["skip"])}</a>
<header class="header">
  <div class="wrap header__in">
    <a class="brand" href="#top" aria-label="{e(name)}">
      {logo(cls="brand__logo")}
      <span class="brand__text"><span class="brand__a">{e(name_a)}</span><span class="brand__b">{e(name_b)}</span></span>
    </a>
    <nav class="nav" aria-label="{'الأقسام' if L == 'ar' else 'Sections'}"><ul>{nav}</ul></nav>
    <div class="header__actions">
      <a class="lang" href="{other_href}" hreflang="{other}" lang="{other}" aria-label="{e(c["switch_aria"])}">{e(c["switch_label"])}</a>
      <a class="icon-btn icon-btn--wa" href="{e(wa)}" target="_blank" rel="noopener" aria-label="{e(c["wa_aria"])}">{icon("wa")}</a>
    </div>
  </div>
</header>'''

    # ---- hero
    hero = f'''
<section class="hero" id="top">
  <picture class="hero__bg" aria-hidden="true"><source media="(min-width: 960px)" srcset="{pre}assets/img/shop-1080.webp"><img src="{pre}assets/img/shop-640.webp" width="640" height="427" alt="" decoding="async" fetchpriority="low"></picture>
  {arcs("hero__arcs")}
  <div class="wrap hero__in">
    <div class="hero__text">
      <p class="chip">{e(c["hero_kicker"])}</p>
      <h1 class="hero__title"><span>{e(c["h1a"])}</span> <span class="accent">{e(c["h1b"])}</span></h1>
      <p class="hero__lead">{e(c["hero_text"])}</p>
      <div class="cta-row" data-hero-cta>
        <a class="btn btn--wa" href="{e(wa)}" target="_blank" rel="noopener">{icon("wa")}<span>{e(c["btn_wa"])}</span></a>
        <a class="btn btn--ghost" href="{call}">{icon("phone")}<span>{e(c["btn_call"])}</span></a>
      </div>
      <p class="hero__where">{icon("pin")}<span>{e(landmark_line)}</span></p>
    </div>
    <div class="hero__visual">
      <div class="hero__scene">
        {photo("hero", L, c["hero_illu"], "hero", eager=True, sizes="(min-width: 960px) 580px, 100vw") if (CFG.get("photos") or {}).get("hero") else HERO_SCENE.replace("{label}", e(c["hero_illu"]))}
        {"" if (CFG.get("photos") or {}).get("hero") else f'<p class="scene-tag">{icon("heart")}<span>{e(c["hero_tag"])}</span></p>'}
      </div>
      <div class="hero__cards">
      <div class="bubble-card" aria-hidden="true">
        <p class="bubble-card__label">{e(c["bubble_label"])}</p>
        <p class="bubble">{e(CFG["whatsapp_message_" + L])}<span class="bubble__meta">{icon("checks")}</span></p>
      </div>
      </div>
      {f'<p class="illu-note">{e(c["illu_note"])}</p>' if ((CFG.get("photos") or {}).get("hero") or {}).get("illustrative") else ""}
    </div>
  </div>
</section>'''

    # ---- signs
    signs = "".join(f'<li class="card sign"><span class="icon-circle">{icon(i)}</span><p>{e(t)}</p></li>' for i, t in c["signs"])
    sec_signs = f'''
<section class="section" id="signs" aria-labelledby="signs-t">
  <div class="wrap">
    <header class="section__head">
      <p class="kicker">{e(c["signs_kicker"])}</p>
      <h2 id="signs-t">{e(c["signs_title"])}</h2>
    </header>
    <ul class="signs" role="list">{signs}</ul>
    <div class="note">
      <p>{e(c["signs_close"])}</p>
      <a class="link-arrow" href="{e(wa)}" target="_blank" rel="noopener"><span>{e(c["signs_cta"])}</span>{icon("arrow")}</a>
    </div>
  </div>
</section>'''

    # ---- journey
    steps = "".join(
        f'<li class="step"><span class="step__num" aria-hidden="true">{n}</span>'
        f'<div class="step__body"><span class="step__icon">{icon(i)}</span>'
        f'<h3><span class="sr">{e(c["step_word"])} {n}: </span>{e(t)}</h3><p>{e(d)}</p></div></li>'
        for n, (i, t, d) in enumerate(c["steps"], 1))
    sec_journey = f'''
<section class="section section--white" id="journey" aria-labelledby="journey-t">
  <div class="wrap">
    <header class="section__head">
      <p class="kicker">{e(c["journey_kicker"])}</p>
      <h2 id="journey-t">{e(c["journey_title"])}</h2>
    </header>
    <ol class="steps" role="list">{steps}</ol>
  </div>
</section>'''

    # ---- aids
    feats = "".join(
        f'<li class="card feat"><span class="icon-circle">{icon(i)}</span><div><h3>{e(t)}</h3><p>{e(d)}</p></div></li>'
        for k, (i, t, d) in c["features"].items() if CFG["features"].get(k))
    sec_aids = f'''
<section class="section" id="aids" aria-labelledby="aids-t">
  <div class="wrap">
    <header class="section__head">
      <p class="kicker">{e(c["aids_kicker"])}</p>
      <h2 id="aids-t">{e(c["aids_title"])}</h2>
      {confirm_chip(L, "features")}
    </header>
    <div class="aids">
      <div class="aids__photo">{photo("devices", L, c["ph_devices"], "wide")}</div>
      <ul class="feats" role="list">{feats}</ul>
    </div>
    <div class="note">
      <p>{e(c["aids_line"])}</p>
      <a class="link-arrow" href="{e(wa)}" target="_blank" rel="noopener"><span>{e(c["signs_cta"])}</span>{icon("arrow")}</a>
    </div>
  </div>
</section>'''

    # ---- doctor
    bio = val("doctor_bio", L)
    bio_html = f"<p>{e(bio)}</p>" if bio else f'<p>{e(c["doctor_default"])}</p><p>{todo_chip(L, c["doctor_todo"])}</p>'
    sec_doctor = f'''
<section class="section section--white" id="doctor" aria-labelledby="doctor-t">
  <div class="wrap doctor">
    <figure class="doctor__photo">{arcs("ring")}{photo("doctor", L, c["ph_doctor"], "round", sizes="(min-width: 860px) 360px, 80vw")}</figure>
    <div class="doctor__text">
      <p class="kicker">{e(c["doctor_kicker"])}</p>
      <h2 id="doctor-t">{e(c["doctor_title"])}</h2>
      <div class="doctor__bio">{bio_html}<p>{confirm_chip(L, "doctor_photo", "photo")}</p></div>
      <div class="cta-row">
        <a class="btn btn--wa" href="{e(wa)}" target="_blank" rel="noopener">{icon("wa")}<span>{e(c["btn_wa"])}</span></a>
      </div>
    </div>
  </div>
</section>'''

    # ---- FAQ
    answers_cfg = [val("price_test", L), val("cnas", L), val("test_duration", L),
                   val("what_to_bring", L), val("appointment_policy", L), None]
    wil = CFG.get(f"wilayas_{L}") or []
    if wil:
        answers_cfg[5] = c["faq_wilayas_yes"] + ("، " if L == "ar" else ", ").join(wil) + "."
    faq_items = []
    for i, q in enumerate(c["faq_q"]):
        a = answers_cfg[i]
        ans = f"<p>{e(a)}</p>" if a else f'<p>{e(c["faq_fallback"][i])}</p><p>{todo_chip(L)}</p>'
        faq_items.append(f'<details class="faq__item"><summary><span>{e(q)}</span><span class="faq__icon">{icon("plus")}</span></summary><div class="faq__a">{ans}</div></details>')
    sec_faq = f'''
<section class="section" id="faq" aria-labelledby="faq-t">
  <div class="wrap wrap--narrow">
    <header class="section__head">
      <p class="kicker">{e(c["faq_kicker"])}</p>
      <h2 id="faq-t">{e(c["faq_title"])}</h2>
    </header>
    <div class="faq">{"".join(faq_items)}</div>
    <p class="faq__more"><a class="link-arrow" href="{e(wa)}" target="_blank" rel="noopener"><span>{e(c["faq_more"])}</span>{icon("arrow")}</a></p>
  </div>
</section>'''

    # ---- contact
    street = val("street_address", L)
    addr_html = f"<p>{e(landmark_line)}</p>" + (f"<p>{e(street)}</p>" if street else f"<p>{todo_chip(L, c['lbl_address_todo'])}</p>")
    if CFG.get("hours"):
        rows = "".join(
            f'<tr><th scope="row">{e(h["label_" + L])}</th><td>{e(c["closed"]) if h.get("closed") else ltr(h["opens"] + " – " + h["closes"])}</td></tr>'
            for h in CFG["hours"])
        hours_html = f'<table class="hours"><caption class="sr">{e(c["lbl_hours"])}</caption><tbody>{rows}</tbody></table>'
    else:
        hours_html = f'<p>{e(c["hours_todo"])}</p><p>{todo_chip(L, c["lbl_hours"])}</p>'
    phones = "".join(
        f'<li><a class="phone" href="{tel(p["tel"])}">{icon("wa" if p.get("whatsapp") else "phone")}{ltr(p["display"])}</a></li>'
        for p in CFG["phones"])
    wl = CFG.get(f"wilayas_{L}") or []
    wil_html = (e(c["wilayas_line"]) + (" : " if L == "fr" else ": ") + e((", " if L == "fr" else "، ").join(wl))) if wl \
        else e(c["wilayas_line"]) + " " + todo_chip(L, c["wilayas_todo"])
    dir_todo = "" if CFG.get("maps_url") else todo_chip(L, c["directions_todo"])
    sec_contact = f'''
<section class="section section--white" id="contact" aria-labelledby="contact-t">
  <div class="wrap">
    <header class="section__head">
      <p class="kicker">{e(c["contact_kicker"])}</p>
      <h2 id="contact-t">{e(c["contact_title"])}</h2>
    </header>
    <div class="contact">
      <div class="card contact__card">
        <figure class="shopfront">
          {photo("shop", L, c["shop_caption"], "wide", sizes="(min-width: 900px) 520px, 90vw")}
          <figcaption>{e(c["shop_contact"])} {confirm_chip(L, "shop_photo")}</figcaption>
        </figure>
        <div class="info">
          <span class="icon-circle">{icon("pin")}</span>
          <div><h3>{e(c["lbl_where"])}</h3>{addr_html}</div>
        </div>
        <div class="info">
          <span class="icon-circle">{icon("clock")}</span>
          <div><h3>{e(c["lbl_hours"])}</h3>{hours_html}</div>
        </div>
        <div class="info">
          <span class="icon-circle">{icon("phone")}</span>
          <div><h3>{e(c["lbl_phones"])}</h3><p class="muted">{e(c["phones_hint"])}</p>
            <ul class="phones" role="list">{phones}</ul>{confirm_chip(L, "phones", "numéros" if L == "fr" else "الأرقام")} {confirm_chip(L, "whatsapp_number", "WhatsApp Business")}</div>
        </div>
        <div class="cta-row cta-row--stack">
          <a class="btn btn--wa" href="{e(wa)}" target="_blank" rel="noopener">{icon("wa")}<span>{e(c["btn_wa"])}</span></a>
          <a class="btn btn--ghost" href="{e(directions_url())}" target="_blank" rel="noopener">{icon("map")}<span>{e(c["btn_directions"])}</span></a>
        </div>
        {f'<p>{dir_todo}</p>' if dir_todo else ''}
      </div>
      <div class="map card">
        <div class="map__canvas">
          <div class="map__art" aria-hidden="true"><span class="map__pin">{icon("pin")}</span></div>
          <div class="map__overlay">
            <button class="btn btn--light" type="button" data-map-embed="{e(embed_url(L))}" data-map-title="{e(c["map_title"] + " – " + name)}">{icon("map")}<span>{e(c["map_btn"])}</span></button>
            <p class="map__note">{e(c["map_note"])}</p>
          </div>
        </div>
      </div>
    </div>
    <p class="wilayas">{wil_html}</p>
  </div>
</section>'''

    # ---- testimonials (template, disabled)
    testimonials = '''
<!--
  TESTIMONIALS: do NOT enable before having real patients' WRITTEN consent
  (name or initials, city, short quote, date of consent kept on file).
<section class="section section--white" id="testimonials" aria-labelledby="testimonials-t">
  <div class="wrap">
    <header class="section__head"><p class="kicker">…</p><h2 id="testimonials-t">…</h2></header>
    <ul class="signs" role="list">
      <li class="card"><blockquote><p>« Real quote, unedited »</p></blockquote><p class="muted">Initials · City</p></li>
    </ul>
  </div>
</section>
-->'''

    # ---- final CTA
    cta = f'''
<section class="section section--cta" aria-labelledby="cta-t">
  <div class="wrap">
    <div class="cta-band">
      {arcs("cta-band__arcs")}
      <div class="cta-band__in">
        {logo(dark=True, cls="cta-band__logo")}
        <h2 id="cta-t">{e(c["cta_text"])}</h2>
        <a class="btn btn--wa btn--lg" href="{e(wa)}" target="_blank" rel="noopener">{icon("wa")}<span>{e(c["cta_btn"])}</span></a>
        <p class="cta-band__or">{e(c["cta_or"])} <a href="{call}">{ltr(CFG["phones"][0]["display"])}</a></p>
      </div>
    </div>
  </div>
</section>'''

    # ---- footer
    social = []
    if CFG.get("facebook_url"):
        social.append(f'<a class="icon-btn icon-btn--dark" href="{e(CFG["facebook_url"])}" target="_blank" rel="noopener" aria-label="{e(c["fb"])}">{icon("fb")}</a>')
    if CFG.get("instagram_url"):
        social.append(f'<a class="icon-btn icon-btn--dark" href="{e(CFG["instagram_url"])}" target="_blank" rel="noopener" aria-label="{e(c["ig"])}">{icon("ig")}</a>')
    fphones = "".join(f'<li><a href="{tel(p["tel"])}">{ltr(p["display"])}</a></li>' for p in CFG["phones"])
    footer = f'''
<footer class="footer">
  <div class="wrap footer__in">
    <div class="footer__brand">
      {logo(dark=True, cls="footer__logo")}
      <p class="footer__name">{e(name)} {confirm_chip(L, "name")}</p>
      <p>{e(landmark_line)}</p>
    </div>
    <div>
      <h2 class="footer__h">{e(c["lbl_phones"])}</h2>
      <ul class="footer__phones" role="list">{fphones}</ul>
    </div>
    <div>
      <h2 class="footer__h">{e(c["footer_social"])}</h2>
      <div class="footer__social">{"".join(social)}</div>
      {'' if CFG.get("instagram_url") else todo_chip(L, "Instagram")}
    </div>
  </div>
  <div class="wrap footer__bottom">
    <p>© <span data-year>{YEAR}</span> {e(name)} · {e(c["footer_privacy"])}</p>
    <a class="lang lang--dark" href="{other_href}" hreflang="{other}" lang="{other}" aria-label="{e(c["switch_aria"])}">{e(c["switch_label"])}</a>
  </div>
</footer>
<a class="fab" href="{e(wa)}" target="_blank" rel="noopener" aria-label="{e(c["wa_aria"])}">{icon("wa")}</a>'''

    head = f'''<!doctype html>
<html lang="{L}" dir="{c["dir"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(c["title"])}</title>
<meta name="description" content="{e(c["description"])}">
<meta name="theme-color" content="#0F2F3D">
<link rel="canonical" href="{page_url}">
<link rel="alternate" hreflang="ar" href="{SITE}/">
<link rel="alternate" hreflang="fr" href="{SITE}/fr/">
<link rel="alternate" hreflang="x-default" href="{SITE}/">
{preload}
<link rel="stylesheet" href="{pre}assets/css/style.css?v={ver("assets/css/style.css")}">
<link rel="icon" href="{pre}assets/img/favicon.svg" type="image/svg+xml">
<link rel="icon" href="{pre}assets/img/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{pre}assets/img/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(name)}">
<meta property="og:title" content="{e(c["title"])}">
<meta property="og:description" content="{e(c["description"])}">
<meta property="og:url" content="{page_url}">
<meta property="og:image" content="{SITE}/assets/img/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{c["og_locale"]}">
<meta property="og:locale:alternate" content="{COPY[other]["og_locale"]}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(c["title"])}">
<meta name="twitter:description" content="{e(c["description"])}">
<meta name="twitter:image" content="{SITE}/assets/img/og-image.png">
<script type="application/ld+json">
{json_ld(L, page_url)}
</script>
<!--
  ANALYTICS SLOTS: disabled on purpose (no trackers, no cookies).
  Only enable after adding a consent banner. Paste the official snippets here:
  - Meta Pixel:        <script>/* fbq('init', 'PIXEL_ID') ... */</script>
  - Google Analytics:  <script async src="https://www.googletagmanager.com/gtag/js?id=G-XXXX"></script>
-->
</head>'''

    body = f'''
<body>
{header}
<main id="main">
{hero}
{sec_signs}
{sec_journey}
{sec_aids}
{sec_doctor}
{sec_faq}
{sec_contact}
{testimonials}
{cta}
</main>
{footer}
<script src="{pre}assets/js/main.js?v={ver("assets/js/main.js")}" defer></script>
</body>
</html>
'''
    return head + body


# --------------------------------------------------------------------------
# TODO list (for README "Waiting for client")
# --------------------------------------------------------------------------
TODO_FIELDS = [
    (lambda: CFG.get("street_address_ar") and CFG.get("street_address_fr"), "`street_address_ar` / `street_address_fr`: full street address (must match Google Business Profile exactly)"),
    (lambda: CFG.get("maps_url"), "`maps_url`: link to the clinic's Google Business Profile (Directions button currently searches the landmark)"),
    (lambda: CFG.get("geo"), "`geo`: GPS coordinates `{\"lat\": .., \"lng\": ..}` (map + JSON-LD)"),
    (lambda: CFG.get("hours"), "`hours`: opening hours (see `_hours_example`)"),
    (lambda: CFG.get("instagram_url"), "`instagram_url`: Instagram link"),
    (lambda: CFG.get("wilayas_ar") and CFG.get("wilayas_fr"), "`wilayas_ar` / `wilayas_fr`: list of other wilayas served"),
    (lambda: CFG.get("cnas_ar"), "`cnas_ar` / `cnas_fr`: CNAS reimbursement yes/no + procedure (FAQ)"),
    (lambda: CFG.get("price_test_ar"), "`price_test_ar` / `price_test_fr`: price of the hearing test, only if the client wants it public (FAQ)"),
    (lambda: CFG.get("test_duration_ar"), "`test_duration_ar` / `test_duration_fr`: how long the test takes (FAQ)"),
    (lambda: CFG.get("what_to_bring_ar"), "`what_to_bring_ar` / `what_to_bring_fr`: what to bring (FAQ)"),
    (lambda: CFG.get("appointment_policy_ar"), "`appointment_policy_ar` / `appointment_policy_fr`: appointment needed or walk-in? (FAQ)"),
    (lambda: CFG.get("doctor_bio_ar"), "`doctor_bio_ar` / `doctor_bio_fr`: qualifications, years of experience, short personal sentence"),
    (lambda: (CFG.get("photos") or {}).get("devices"), "`photos.devices`: real hearing aids in a hand, next to a coin"),
    (lambda: not ((CFG.get("photos") or {}).get("hero") or {}).get("illustrative"), "`photos.hero`: real, consented photo for the hero (current one is illustrative)"),
    (lambda: (CFG.get("photos") or {}).get("doctor"), "`photos.doctor`: real portrait of the doctor"),
    (lambda: (CFG.get("photos") or {}).get("shop"), "`photos.shop`: photo of the storefront"),
]


def todo_list():
    items = [f"- [ ] {d}" for ok, d in TODO_FIELDS if not ok()]
    items += [f"- [ ] **Confirm** `{k}`: {v}" for k, v in CFG.get("_confirm", {}).items()]
    return items


def update_readme(items):
    f = ROOT / "README.md"
    if not f.exists():
        return
    s = f.read_text(encoding="utf-8")
    block = "<!-- TODO:START (generated by build.py) -->\n" + "\n".join(items) + "\n<!-- TODO:END -->"
    s = re.sub(r"<!-- TODO:START.*?<!-- TODO:END -->", lambda m: block, s, flags=re.S)
    f.write_text(s, encoding="utf-8")


def main():
    clean = lambda s: re.sub(r"<p>\s*</p>", "", s)
    (ROOT / "index.html").write_text(clean(render("ar")), encoding="utf-8")
    (ROOT / "fr").mkdir(exist_ok=True)
    (ROOT / "fr" / "index.html").write_text(clean(render("fr")), encoding="utf-8")
    today = datetime.date.today().isoformat()
    alts = (f'    <xhtml:link rel="alternate" hreflang="ar" href="{SITE}/"/>\n'
            f'    <xhtml:link rel="alternate" hreflang="fr" href="{SITE}/fr/"/>\n'
            f'    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}/"/>\n')
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        f'  <url>\n    <loc>{SITE}/</loc>\n    <lastmod>{today}</lastmod>\n{alts}  </url>\n'
        f'  <url>\n    <loc>{SITE}/fr/</loc>\n    <lastmod>{today}</lastmod>\n{alts}  </url>\n'
        '</urlset>\n', encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    items = todo_list()
    update_readme(items)
    print("Built index.html, fr/index.html, sitemap.xml, robots.txt")
    print(f"{len(items)} item(s) waiting for client:")
    print("\n".join(items))


if __name__ == "__main__":
    main()
