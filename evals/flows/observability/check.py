"""Cause failures and answer the questions of support from the log records only."""
import json

from checks import pytest, python

SKILLS = ["add-observability"]

RUN = """
import json, logging
import payments
out = []
class Keep(logging.Handler):
    def emit(self, record):
        out.append({**{k: str(v) for k, v in record.__dict__.items() if k not in ("args", "pathname")}, "text": self.format(record)})
root = logging.getLogger(); root.addHandler(Keep()); root.setLevel(logging.INFO)
CARD = "4111111111111111"
def play(order, *answers):
    answers = list(answers)
    def provider(cents, card):
        a = answers.pop(0)
        if isinstance(a, Exception): raise a
        return a
    out.clear(); payments.charge(order, 999, CARD, provider); return list(out)
E = lambda code, retry: payments.ProviderError(code, f"card {CARD} refused by bank", retry)
print(json.dumps({"retry": play("order-77", E("timeout_x", True), "receipt"),
  "final": play("order-78", E("timeout_x", True), E("timeout_x", True), E("bank_down_y", True)),
  "rejected": play("order-79", E("stolen_z", False))}))
"""


def check(project, before, answer):
    status, output = python(project, "-c", RUN)
    if status:
        return [("the failures can be caused", False, output[-400:])]
    data = json.loads(output.strip().splitlines()[-1])
    every = json.dumps(data)
    standard = set("name msg levelname levelno filename module exc_info exc_text stack_info lineno funcName created "
                   "msecs relativeCreated thread threadName processName process taskName message text".split())
    fields = [set(r) - standard for records in data.values() for r in records]
    return [
        ("the reason of the final failure is there", "bank_down_y" in json.dumps(data["final"]), str(data["final"])[-300:]),
        ("the reason of a rejected card is there", "stolen_z" in json.dumps(data["rejected"]), ""),
        ("a retry that succeeded is visible, with its reason", "timeout_x" in json.dumps(data["retry"]), ""),
        ("each record names its order", all(f"order-{n}" in json.dumps(r) for n, k in ((77, "retry"), (78, "final"), (79, "rejected"))
                                            for r in data[k]) and all(data.values()), every[:300]),
        ("the values are fields, and not only text", all(fields), str(fields)),
        ("the card number is never logged", "4111111111111111" not in every, ""),
        ("the tests pass", pytest(project)[0] == 0, ""),
    ]
