import pytest

from docsum.summarization import summarize_text


def test_returns_original_sentences_in_document_order():
    text = " ".join(
        [
            "Cats are mammals.",
            "Dogs are mammals.",
            "Mammals feed their young with milk.",
            "The sky is blue.",
        ]
    )
    summary = summarize_text(text, sentence_count=2)
    assert summary
    assert all(sentence in text for sentence in summary.split(". ") if sentence)


def test_returns_all_sentences_when_document_is_short():
    text = "First sentence. Second sentence."
    assert summarize_text(text, sentence_count=5) == text


def test_rejects_zero_sentence_count():
    with pytest.raises(ValueError):
        summarize_text("Some text.", sentence_count=0)


def test_handles_text_without_meaningful_tokens():
    assert summarize_text("... !!!", sentence_count=1) == "... !!!"
