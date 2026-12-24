"""Quiz marking and progress calculations. No Streamlit code in here."""

WEAK_BELOW_PERCENT = 60


def mark_quiz(questions, answers):
    """Compare each answer with the correct one. Unanswered (None) is wrong."""
    return [
        {"topic": question["topic"], "correct": answer == question["answer"]}
        for question, answer in zip(questions, answers, strict=True)
    ]


def add_results(progress, results):
    """Return a new progress dictionary that includes these quiz results."""
    updated = {topic: dict(marks) for topic, marks in progress.items()}
    for result in results:
        marks = updated.setdefault(result["topic"], {"correct": 0, "total": 0})
        marks["correct"] += int(result["correct"])
        marks["total"] += 1
    return updated


def topic_percentages(progress):
    """Return the score of each topic as a whole-number percentage."""
    return {
        topic: round(100 * marks["correct"] / marks["total"])
        for topic, marks in progress.items()
    }


def weak_topics(percentages):
    """Return the topics that score below the limit, weakest first."""
    weak = [topic for topic, score in percentages.items() if score < WEAK_BELOW_PERCENT]
    return sorted(weak, key=percentages.get)
