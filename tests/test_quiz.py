from quiz import add_results, mark_quiz, topic_percentages, weak_topics

QUESTIONS = [
    {"topic": "Cells", "answer": "A"},
    {"topic": "Atoms", "answer": "B"},
]


def test_right_wrong_and_missing_answers():
    results = mark_quiz(QUESTIONS, ["A", None])

    assert results == [
        {"topic": "Cells", "correct": True},
        {"topic": "Atoms", "correct": False},
    ]


def test_results_are_added_without_changing_the_original():
    before = {"Cells": {"correct": 1, "total": 2}}

    after = add_results(before, mark_quiz(QUESTIONS, ["A", "C"]))

    assert after == {
        "Cells": {"correct": 2, "total": 3},
        "Atoms": {"correct": 0, "total": 1},
    }
    assert before == {"Cells": {"correct": 1, "total": 2}}


def test_percentages():
    assert topic_percentages({"Cells": {"correct": 2, "total": 3}}) == {"Cells": 67}


def test_weak_topics_are_weakest_first_and_exclude_the_limit():
    assert weak_topics({"Cells": 60, "Atoms": 50, "Waves": 20}) == ["Waves", "Atoms"]
