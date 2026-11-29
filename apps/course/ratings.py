STAR_THRESHOLDS = (60, 75, 85, 95)


def stars_for_accuracy(accuracy):
    if accuracy is None:
        return 0
    return 1 + sum(accuracy >= threshold for threshold in STAR_THRESHOLDS)
