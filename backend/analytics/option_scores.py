OPTION_SCORES = {
    "Excellent": 5,
    "Very Good": 4,
    "Good": 3,
    "Average": 2,
    "Poor": 1
}


def get_score(option_text: str) -> int:
    return OPTION_SCORES.get(option_text.strip(), 0)