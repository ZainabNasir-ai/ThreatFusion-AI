
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# ---------------------------------------------------------
# 1. Extract indicators from threat descriptions
# ---------------------------------------------------------

def extract_indicators(text: str) -> dict:
    text = text or ""

    urls = re.findall(
        r"https?://[^\s<>\"']+",
        text,
        re.IGNORECASE
    )

    # Remove common punctuation from extracted URLs.
    urls = [url.rstrip(".,;:!?)\"]}") for url in urls]

    domains = re.findall(
        r"\b(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}\b",
        text
    )

    ipv4 = re.findall(
        r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
        text
    )

    # Keep only syntactically valid IPv4 addresses.
    valid_ips = []

    for ip in ipv4:
        parts = ip.split(".")

        if len(parts) == 4 and all(
            part.isdigit() and 0 <= int(part) <= 255
            for part in parts
        ):
            valid_ips.append(ip)

    hashes = re.findall(
        r"\b(?:[a-fA-F0-9]{32}|[a-fA-F0-9]{40}|[a-fA-F0-9]{64})\b",
        text
    )

    return {
        "urls": sorted(set(url.lower() for url in urls)),
        "domains": sorted(set(domain.lower() for domain in domains)),
        "ip_addresses": sorted(set(valid_ips)),
        "hashes": sorted(set(h.lower() for h in hashes))
    }


# ---------------------------------------------------------
# 2. Compare all threat descriptions using one TF-IDF model
# ---------------------------------------------------------

def calculate_corpus_similarity(
    target_description: str,
    descriptions: list
) -> list:

    if not descriptions:
        return []

    cleaned_descriptions = [
        description or ""
        for description in descriptions
    ]

    try:
        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            sublinear_tf=True
        )

        vectors = vectorizer.fit_transform(cleaned_descriptions)

        target_vector = vectorizer.transform([
            target_description or ""
        ])

        scores = cosine_similarity(
            target_vector,
            vectors
        )[0]

        return [
            round(float(score), 4)
            for score in scores
        ]

    except ValueError:
        # Handles empty descriptions or documents without usable vocabulary.
        return [0.0] * len(descriptions)


# ---------------------------------------------------------
# 3. Find related threat records
# ---------------------------------------------------------

def find_related_threats(
    target_threat: dict,
    all_threats: list,
    similarity_threshold: float = 0.10
) -> list:

    target_description = target_threat.get("description", "")

    target_indicators = extract_indicators(
        target_description
    )

    # Exclude the target itself from comparison.
    other_threats = [
        threat for threat in all_threats
        if threat.get("_id") != target_threat.get("_id")
    ]

    descriptions = [
        threat.get("description", "")
        for threat in other_threats
    ]

    # Calculate all similarities using the same corpus vocabulary.
    similarity_scores = calculate_corpus_similarity(
        target_description,
        descriptions
    )

    related = []

    for index, threat in enumerate(other_threats):

        other_description = threat.get("description", "")

        other_indicators = extract_indicators(
            other_description
        )

        similarity = similarity_scores[index]

        # Find indicators present in both reports.
        shared_indicators = {}

        for category in target_indicators:

            common = sorted(
                set(target_indicators[category])
                & set(other_indicators[category])
            )

            if common:
                shared_indicators[category] = common

        # Explain why this report was matched.
        match_reasons = []

        if similarity >= similarity_threshold:
            match_reasons.append(
                "Textual similarity"
            )

        if shared_indicators:
            match_reasons.append(
                "Shared indicators"
            )

        # Include a report if either matching condition is satisfied.
        if match_reasons:

            related.append({
                "threat_id": str(threat.get("_id", "")),
                "threat_name": threat.get(
                    "threat_name", "Unknown"
                ),
                "threat_type": threat.get(
                    "threat_type", "Unknown"
                ),
                "severity": threat.get(
                    "severity", "Unknown"
                ),
                "similarity_score": similarity,
                "shared_indicators": shared_indicators,
                "match_reasons": match_reasons
            })

    # Prioritize shared indicators, then higher textual similarity.
    related.sort(
        key=lambda item: (
            bool(item["shared_indicators"]),
            item["similarity_score"]
        ),
        reverse=True
    )

    return related
