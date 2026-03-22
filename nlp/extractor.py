def extract_features(description):
    """Extract structured features from a Bulgarian listing description."""

    if not description:
        return {}
    
    text = description.lower()
    
    heating_type = None
    heating_keywords = {
        "тец": "ТЕЦ",
        "парно": "парно",
        "климатик": "климатик",
        "газ": "газ",
        "ток": "ток"
    }
    for keyword, label in heating_keywords.items():
        if keyword in text:
            heating_type = label
            break
    
    features = {
        "nearby_metro": any(word in text for word in ["метро", "метростанция", "метрото"]),
        "nearby_university": any(word in text for word in ["университет", "университета", "унсс", "нса", "су", "нбу"]),
        "is_furnished": any(word in text for word in ["обзаведен", "мебели"]),
        "has_balcony": any(word in text for word in ["балкон", "тераса"]),
        "heating_type": heating_type,
        "has_roommates": any(word in text for word in ["съквартирант", "съквартиранти", "споделено жилище"]),
        "nearby_supermarket": any(word in text for word in ["магазин", "супермаркет", "лидл", "кауфланд", "фантастико", "билла", "т-маркет"]),
        "nearby_park": any(word in text for word in ["парк", "градина"]),
        "has_parking": any(word in text for word in ["парк", "паркомясто", "гараж"])
    }

    return features

    