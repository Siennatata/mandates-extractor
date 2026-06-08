from mandates.mandates_extractor import (find_decision_number, split_decisions,split_paragraphs)


def test_find_decision_number():
    text = "Decision 11/CP.20\nReport of the Global Environment Facility"
    assert find_decision_number(text) == "11/CP.20"


def test_split_decisions():
    text = """
    Decision 6/CP.17
    The Conference of the Parties,
    1. Requests the secretariat to prepare a report.

    Decision 7/CP.17
    The Conference of the Parties,
    1. Invites Parties to submit their views.

    Cognizant of decisions 2/CMP.1, 3/CMP.1 and its annexes, 5/CMP.1, 6/CMP.1, 4/CMP.1 and its annexes, 8/CMP.1, and 29/CMP.1
    """

    decisions = split_decisions(text)

    assert len(decisions) == 2
    assert decisions[0]["decision"] == "6/CP.17"
    assert decisions[1]["decision"] == "7/CP.17"

   


def test_split_paragraphs_keeps_subparagraphs():
    text = """
    1. Requests the secretariat to organize the following workshops:
    (a) A technical workshop on water and climate change;
    (b) A technical workshop on ecosystem-based approaches;
    2. Invites Parties to submit their views.
    """

    paragraphs = split_paragraphs(text)

    assert len(paragraphs) == 2
    assert "(a) A technical workshop" in paragraphs[0]
    assert paragraphs[1].startswith("2. Invites")