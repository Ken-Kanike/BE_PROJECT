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
    (re.compile(r'\b(lower|lb|नीचे|लोअर|लोवर|कீழ்|లోయర్|નીચેની|খালি|खालची)\b', re.I), 'LB'),
    (re.compile(r'\b(middle|mb|मध्य|बीच|मिडिल|நடு|మిడిల్|વચ્ચેની|মাঝের)\b', re.I), 'MB'),
    (re.compile(r'\b(upper|ub|ऊपर|अपर|மேல்|అప్పర్|ઉપરની|উপরের|वरची)\b', re.I), 'UB'),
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


def is_book_for_me_query(text: str) -> bool:
    """Detects if user says to book for themselves using saved profile."""
    t = text.lower()
    for_me_phrases = [
        "for me", "for myself", "my ticket", "book for me",
        "मेरे लिए", "मेरे नाम", "मेरे खुद के लिए", "हाँ मेरे लिए", "मेरे लिए बुक",
        "எனக்காக", "என் பெயரில்",
        "నా కోసం", "నా పేరుతో",
        "મારા માટે", "મારા નામે",
        "माझ्यासाठी", "माझ्या नावावर",
        "আমার জন্য", "আমার নামে"
    ]
    return any(p in t for p in for_me_phrases)


STOP_PROFILE_WORDS = {
    'update', 'change', 'details', 'detail', 'profile', 'ticket', 'train', 'book',
    'चेंज', 'बदल', 'बदलकर', 'अपडेट', 'डिटेल', 'डिटेल्स', 'प्रोफाइल', 'प्रोफ़ाइल',
    'कर', 'दो', 'दीजिए', 'रखो', 'रखिए', 'टू', 'to', 'को', 'है', 'था', 'रखना',
    'and', 'aur', 'और', 'मत्तु', 'మరియు', 'તેમજ', 'এবং', 'आणि'
}


def _clean_extracted_name(cand: str) -> Optional[str]:
    """Cleans punctuation, delimiters, and stop words from candidate name."""
    cand = re.split(r'\b(and|aur|और|with|&|उम्र|age|मोबाइल|phone|पता|address)\b', cand, flags=re.I)[0]
    tokens = [t for t in cand.split() if t.lower() not in STOP_PROFILE_WORDS]
    if tokens:
        return ' '.join(tokens[:2])
    return None


def extract_profile_fields(text: str) -> Dict[str, Any]:
    """Extracts profile fields (name, age, mobile, address, berth) from text across Indic languages."""
    fields: Dict[str, Any] = {}
    norm = text.translate(INDIC_DIGITS_TABLE)

    # 1. Mobile
    mobile_match = re.search(r'\b([6-9]\d{9})\b', norm)
    if mobile_match:
        fields['mobile'] = mobile_match.group(1)

    # 2. Email
    email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)
    if email_match:
        fields['email'] = email_match.group(0)

    # 3. Age
    age_match = re.search(r'(?:age|उम्र|आयु|वय|साल|वर्ष)[^\d]{0,20}(\d{1,2})\b', norm, re.I)
    if not age_match:
        age_match = re.search(r'\b(\d{1,2})\s*(?:years|वर्ष|साल)\b', norm, re.I)
    if not age_match and re.search(r'\b(?:age|उम्र|आयु)\b', norm, re.I):
        age_match = re.search(r'(?:to|टू)\s*(\d{1,2})\b', norm, re.I)
    if age_match:
        fields['age'] = int(age_match.group(1))

    # 4. Gender
    if GENDER_FEMALE_REGEX.search(norm):
        fields['gender'] = 'F'
    elif re.search(r'\b(male|man|m\b|पुरुष|ஆண்|పురుషుడు|પુરુષ|পুরুষ)\b', norm, re.I):
        fields['gender'] = 'M'

    # 5. Berth
    for pattern, b_code in BERTH_PATTERNS:
        if pattern.search(norm):
            fields['berth_preference'] = b_code
            break

    # 6. Name Extraction (Multi-pattern)
    # Case A: 'to / टू <Name>' in context of name change (e.g. "नाम चेंज कर दो टू राकेश", "change name to Rakesh")
    m_to = re.search(r'(?:to|टू)\s+([A-Za-z\u0900-\u097F\u0B80-\u0BFF\u0C00-\u0C7F\u0A80-\u0AFF\u0980-\u09FF]+(?:\s+[A-Za-z\u0900-\u097F\u0B80-\u0BFF\u0C00-\u0C7F\u0A80-\u0AFF\u0980-\u09FF]+)?)', text, re.I)
    if m_to and any(k in text.lower() for k in ['name', 'नाम', 'डिटेल', 'profile', 'बदल', 'चेंज', 'பெயர்', 'పేరు', 'નામ', 'नाव', 'নাম']):
        cand_name = _clean_extracted_name(m_to.group(1))
        if cand_name:
            fields['full_name'] = cand_name

    # Case B: 'नाम बदलकर / चेंज करके / बदल कर <Name> कर दो / रखो'
    if 'full_name' not in fields:
        m_change = re.search(r'(?:नाम|name)\s*(?:चेंज\s*करके|बदलकर|बदल\s*कर|चेंज|बदल)?\s*([A-Za-z\u0900-\u097F\u0B80-\u0BFF\u0C00-\u0C7F\u0A80-\u0AFF\u0980-\u09FF]+(?:\s+[A-Za-z\u0900-\u097F\u0B80-\u0BFF\u0C00-\u0C7F\u0A80-\u0AFF\u0980-\u09FF]+)?)\s*(?:कर\s*दो|रखो|रखिए|कर\s*दीजिए|करा|કરવા)', text, re.I)
        if m_change:
            raw_cand = m_change.group(1).strip()
            raw_cand = re.sub(r'^(?:को|to|टू|चेंज|बदल|करके)\s+', '', raw_cand, flags=re.I).strip()
            cand_name = _clean_extracted_name(raw_cand)
            if cand_name:
                fields['full_name'] = cand_name

    # Case C: Explicit 'name: X', 'नाम: X', 'नाम है X', 'name is X'
    if 'full_name' not in fields:
        m_explicit = re.search(r'(?:name\s+is|name\s*[:=]|नाम\s*है|नाम\s*[:=])\s*([A-Za-z\u0900-\u097F\u0B80-\u0BFF\u0C00-\u0C7F\u0A80-\u0AFF\u0980-\u09FF]+(?:\s+[A-Za-z\u0900-\u097F\u0B80-\u0BFF\u0C00-\u0C7F\u0A80-\u0AFF\u0980-\u09FF]+)?)', text, re.I)
        if m_explicit:
            cand_name = _clean_extracted_name(m_explicit.group(1))
            if cand_name:
                fields['full_name'] = cand_name

    # 7. Address
    addr_match = re.search(r'(?:address|पता|पत्ता|मुखவரி|చిరునామా|સરનામું|ঠিকানা)\s*(?:change\s*to|to|टू|को|कर\s*दो|[:=])?\s*([A-Za-z0-9\u0900-\u097F\u0B80-\u0BFF\u0C00-\u0C7F\u0A80-\u0AFF\u0980-\u09FF,\s-]{3,60})', text, re.I)
    if addr_match:
        raw_addr = addr_match.group(1).strip()
        raw_addr = re.sub(r'\s*(?:कर\s*दो|कर\s*दीजिए|रखो|रखिए|कर\s*दे)\s*$', '', raw_addr).strip()
        if len(raw_addr) >= 3:
            fields['address'] = raw_addr

    return fields

