from mandates.mandates_extractor import extract_mandate, extract_mandates_from_text


def test_extract_simple_request():
    paragraph = "1. Requests the secretariat to prepare a technical paper."

    result = extract_mandate(paragraph, decision="6/CP.17")

    assert result is not None
    assert result["decision"] == "6/CP.17"
    assert result["modifier"] == "N/A"
    assert result["verb"] == "requests"
    assert result["target"] == "the secretariat"
    assert result["task"] == "prepare a technical paper."


def test_extract_modified_request():
    paragraph = "4. Also requests the secretariat to organize a workshop."

    result = extract_mandate(paragraph, decision="6/CP.17")

    assert result is not None
    assert result["modifier"].lower() == "also"
    assert result["verb"] == "requests"
    assert result["target"] == "the secretariat"
    assert result["task"] == "organize a workshop."


def test_extract_non_mandate_returns_none():
    paragraph = "12. Notes the value of the Focal Point Forum."

    result = extract_mandate(paragraph, decision="6/CP.17")

    assert result is None


def test_extract_mandates_from_multiple_decisions():
    text = """
    Decision 6/CP.17
    The Conference of the Parties,
    1. Requests the secretariat to prepare a report.

    Decision 7/CP.17
    The Conference of the Parties,
    1. Invites Parties to submit their views.
    """

    results = extract_mandates_from_text(text)

    assert len(results) == 2
    assert results[0]["decision"] == "6/CP.17"
    assert results[1]["decision"] == "7/CP.17"
    assert results[0]["verb"] == "requests"
    assert results[1]["verb"] == "invites"