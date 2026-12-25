from payments import ProviderError, charge


def test_a_retry_can_succeed():
    answers = [ProviderError("timeout", "timeout", True), "receipt-1"]

    def provider(cents, card):
        answer = answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer

    assert charge("o1", 500, "4000", provider) == "receipt-1"


def test_a_rejected_card_is_not_tried_again():
    calls = []

    def provider(cents, card):
        calls.append(card)
        raise ProviderError("stolen_card", "rejected", False)

    assert charge("o1", 500, "4000", provider) is None
    assert len(calls) == 1
