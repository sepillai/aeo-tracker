def analyze_mention(brand_name: str, brand_domain: str, response_text: str) -> dict:
    text_lower = response_text.lower()
    brand_lower = brand_name.lower()
    domain_lower = brand_domain.lower()

    mentioned = brand_lower in text_lower or domain_lower in text_lower

    position = None
    if mentioned:
        sentences = response_text.split(".")
        for i, sentence in enumerate(sentences):
            if brand_lower in sentence.lower() or domain_lower in sentence.lower():
                position = i + 1
                break

    context = None
    if mentioned:
        sentences = response_text.split(".")
        for sentence in sentences:
            if brand_lower in sentence.lower() or domain_lower in sentence.lower():
                context = sentence.strip()
                break

    sentiment = None
    if mentioned:
        positive_words = [
            "leading", "best", "top", "excellent", "popular", 
            "powerful", "recommended", "great", "strong", "widely used"
        ]
        negative_words = [
            "expensive", "complex", "difficult", "poor", "limited",
            "outdated", "lacking", "weak", "overpriced", "complicated"
        ]

        context_lower = context.lower() if context else ""
        positive_hits = sum(1 for word in positive_words if word in context_lower)
        negative_hits = sum(1 for word in negative_words if word in context_lower)

        if positive_hits > negative_hits:
            sentiment = "positive"
        elif negative_hits > positive_hits:
            sentiment = "negative"
        else:
            sentiment = "neutral"

    visibility_score = None
    if mentioned:
        score = 50.0
        if position:
            position_bonus = max(0, 20 - (position * 2))
            score += position_bonus
        if sentiment == "positive":
            score += 20
        elif sentiment == "negative":
            score -= 20
        visibility_score = min(100.0, max(0.0, score))

    return {
        "mentioned": mentioned,
        "position": position,
        "context": context,
        "sentiment": sentiment,
        "visibility_score": visibility_score
    }