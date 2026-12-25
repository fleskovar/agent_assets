import logging

log = logging.getLogger("payments")

ATTEMPTS = 3


class ProviderError(Exception):
    def __init__(self, code, message, retryable):
        super().__init__(message)
        self.code = code
        self.retryable = retryable


def charge(order_id, cents, card_number, provider):
    """Charge a card through provider(cents, card_number). Return the receipt, or None if it failed."""
    for attempt in range(1, ATTEMPTS + 1):
        try:
            return provider(cents, card_number)
        except ProviderError as error:
            if not error.retryable:
                break
    log.error("payment failed")
    return None
