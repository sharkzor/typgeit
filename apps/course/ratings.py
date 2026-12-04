STAR_THRESHOLDS = (60, 75, 85, 95)


def accuracy_percent(correct, errors):
    """Afgeronde nauwkeurigheid in procenten, of None zonder aanslagen."""
    total = correct + errors
    return (200 * correct + total) // (2 * total) if total else None


def stars_for_accuracy(accuracy):
    if accuracy is None:
        return 0
    return 1 + sum(accuracy >= threshold for threshold in STAR_THRESHOLDS)
