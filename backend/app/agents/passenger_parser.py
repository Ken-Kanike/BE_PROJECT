"""
Passenger Entity & Detail Extractor
===================================
Extracts passenger name, age, gender, and berth preference from natural language
queries across all 7 Indian languages (English, Hindi, Tamil, Telugu, Gujarati, Marathi, Bengali).
"""

import re
from typing import Dict, Any, Optional

# Indic numeral mapping to standard ASCII digits
INDIC_DIGITS_TABLE = str.maketrans(
    '०१२३४५६७८९০১২৩৪৫৬৭৮৯૦૧૨૩૪૫૬૭૮૯௦౧౨౩౪౫౬౭౮౯௧௨௩௪௫௬௭௮௯',
    '0123456789012345678901234567890123456789123456789'
)

GENDER_FEMALE_REGEX = re.compile(
    r'\b(female|woman|\bf\b|girl|mother|wife|sister|daughter|dadi|nani|aunty|'
    r'महिला|स्त्री|लड़की|माता|पत्नी|बहन|दादी|नानी|'
    r'பெண்|மகள்|தாய்|மனைவி|'
    r'మహిళ|స్త్రీ|తల్లి|భార్య|'
    r'સ્ત્રી|મહિલા|માતા|પત્ની|'
    r'মহিলা|মেয়ে|মা|স্ত্রী)\b',
    re.IGNORECASE
)

BERTH_PATTERNS = [
    (re.compile(r'\b(lower|lb|नीचे|कீழ்|లోయర్|નીચેની|খালি|खालची)\b', re.I), 'LB'),
    (re.compile(r'\b(middle|mb|मध्य|बीच|நடு|మిడిల్|વચ્ચેની|মাঝের)\b', re.I), 'MB'),
    (re.compile(r'\b(upper|ub|ऊपर|மேல்|అప్పర్|ઉપરની|উপরের|वरची)\b', re.I), 'UB'),
    (re.compile(r'\b(side lower|sl|साइड लोअर|సైడ్ లోయర్)\b', re.I), 'SL'),
    (re.compile(r'\b(side upper|su|साइड अपर|సైడ్ అప్పర్)\b', re.I), 'SU')
]

STOP_WORDS = {
    'i', 'want', 'to', 'book', 'ticket', 'for', 'passenger', 'name', 'is', 'years', 'old', 'age',
    'and', 'berth', 'seat', 'male', 'female', 'lower', 'middle', 'upper',
    'टिकट', 'बुक', 'करना', 'है', 'के', 'लिए', 'यात्री', 'नाम', 'साल', 'वर्ष', 'उम्र', 'सीट', 'बर्थ',
    'டிக்கெட்', 'பதிவு', 'செய்ய', 'வேண்டும்', 'பெயர்', 'வயது', 'படுக்கை',
    'టికెట్', 'బుక్', 'చేయాలి', 'పేరు', 'సంవత్సరాలు', 'బెర్త్',
    'ટિકિટ', 'બુક', 'કરવી', 'છે', 'નામ', 'વર્ષ', 'બર્થ',
    'টিকিট', 'বুক', 'করতে', 'চাই', 'নাম', 'বছর', 'বার্থ'
}


def is_passenger_info_query(text: str) -> bool:
    """Detects if query contains passenger details (age, name, gender, or berth)."""
    norm = text.translate(INDIC_DIGITS_TABLE)
    has_age = bool(re.search(r'\b(1[0-9]|[2-9][0-9])\b', norm))
    has_gender = bool(re.search(r'\b(male|female|man|woman|m\b|f\b|पुरुष|महिला|ஆண்|பெண்|పురుషుడు|మహిళ|પુરુષ|સ્ત્રી|পুরুষ|মহিলা)\b', norm, re.I))
    has_berth = any(pattern.search(norm) for pattern, _ in BERTH_PATTERNS)
    return has_age or has_gender or has_berth


def extract_passenger_details(text: str) -> Dict[str, Any]:
    """
    Parses natural language passenger description into structured fields:
    { "name": str, "age": int, "gender": "M"|"F", "berth_preference": "LB"|"MB"|"UB"|"SL"|"SU" }
    """
    normalized = text.translate(INDIC_DIGITS_TABLE)

    # 1. Extract Age
    age_match = re.search(r'\b(1[0-9]|[2-9][0-9])\b', normalized)
    age = int(age_match.group(1)) if age_match else 28

    # 2. Extract Gender
    gender = 'F' if GENDER_FEMALE_REGEX.search(normalized) else 'M'

    # 3. Extract Berth Preference
    berth = 'LB'
    for pattern, b_code in BERTH_PATTERNS:
        if pattern.search(normalized):
            berth = b_code
            break

    # 4. Extract Name
    # Clean out age, numbers, and common delimiters
    clean_parts = re.split(r'[,।|;\n]+', text)
    candidate_tokens = []
    for token in clean_parts[0].split():
        clean_tok = re.sub(r'[^\w\s]', '', token).strip()
        if not clean_tok or re.search(r'\d', clean_tok):
            continue
        if clean_tok.lower() in STOP_WORDS:
            continue
        candidate_tokens.append(clean_tok)

    if candidate_tokens:
        name = ' '.join(candidate_tokens[:2])
    else:
        # Fallback to general passenger name
        name = 'Passenger 1'

    # Clean name if it accidentally picked up verbs
    if len(name) < 2 or name.lower() in ['book', 'ticket', 'train', 'seat']:
        name = 'Passenger 1'

    return {
        'name': name,
        'age': age,
        'gender': gender,
        'berth_preference': berth
    }
