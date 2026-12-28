"""Count how often the exact-amount search finds an unrelated transfer, from the pinned offline replay.

Run `python -m scripts.amount_collisions`. It prints the placebo rate, the in-band transfers that are not a
route credit, which burns they sit on, the payee's onward transfers, and the same-wallet credits from the
forwarding address. Every number in the README, RESULTS and the post drafts about amount collisions comes
from this output. It makes no network reads.

Field distinction: `burns_with_no_unrelated_in_band` (20) counts burns where no unrelated transfer appears in
the search window (the payee's own same-amount onward forward may still appear); `only_in_band_transfer_burns`
(4) counts the stricter subset where the paired credit is the only in-band transfer at all."""
from collections import Counter
from contextlib import redirect_stdout
from decimal import Decimal
import io
import json

from scripts import verify_redemption_study as study
from scripts import verify_ustb_delayed as delayed

SUBSTANTIVE_RAW = 10**6  # one USDC, the substantive-credit threshold used by the same-wallet control


def usdc(gross_numerator):
    return str(Decimal(gross_numerator).scaleb(-12).quantize(Decimal("0.01")))


def later(log, credit):
    return (log["block"],log["log_index"]) > (credit["block"],credit["log_index"])


def classify_candidates(pairs):
    """Split each paired burn's in-band later transfers into the credit, onward transfers and unrelated hits.

    An onward transfer is sent by the paired recipient to the address most often receiving such transfers.
    Anything else in band that is not the paired credit is unrelated."""
    forwards = Counter()
    for pair in pairs:
        credit = pair["credit"]
        if credit is None:
            continue
        for log in pair["after_candidates"]:
            if later(log, credit) and log["sender"] == credit["recipient"] and (log["tx"], log["log_index"]) != (credit["tx"], credit["log_index"]):
                forwards[log["recipient"]] += 1
    forward_to = forwards.most_common(1)[0][0] if forwards else None
    if len(forwards)>1 and forwards.most_common(2)[1][1]==forwards[forward_to]:
        forward_to = None
    rows = []
    for pair in pairs:
        credit = pair["credit"]
        others = [log for log in pair["after_candidates"]
                  if credit is None or (log["tx"], log["log_index"]) != (credit["tx"], credit["log_index"])]
        onward = [log for log in others if credit is not None and log["sender"] == credit["recipient"]
                  and log["recipient"] == forward_to and later(log, credit)]
        rows.append({
            "burn_block": pair["burn_block"], "gross_usdc": usdc(pair["gross_numerator"]),
            "in_band_after_burn": len(pair["after_candidates"]), "route_credit": credit is not None,
            "onward_to_forward_address": len(onward), "unrelated": len(others) - len(onward),
        })
    return forward_to, rows


def onward_blocks(pairs, forward_to):
    """Blocks of the payee's onward transfers to the forward address (window-limited: only those in band)."""
    return sorted({log["block"] for pair in pairs if pair["credit"] is not None for log in pair["after_candidates"]
                   if later(log, pair["credit"]) and log["sender"] == pair["credit"]["recipient"] and log["recipient"] == forward_to
                   and (log["tx"], log["log_index"]) != (pair["credit"]["tx"], pair["credit"]["log_index"])})


def burner_credits_from_forward(forward_to, pin_path=None, onward=()):
    """Substantive USDC credits to the burning wallet in the pinned same-wallet control, by sender.

    `blocks_to_nearest_onward` is, per credit, the signed block distance to the nearest onward transfer in
    `onward` (positive when the onward transfer is later)."""
    pin = json.loads((pin_path or delayed.PIN).read_text())
    credits = {}
    for burn in pin["burns"]:
        for credit in burn["credits"]:
            if credit["usdc_raw"] > SUBSTANTIVE_RAW:
                credits[credit["tx"], credit["log_index"]] = credit
    rows = sorted(credits.values(), key=lambda credit: (credit["block"], credit["log_index"]))
    return {
        "substantive_credits": len(rows),
        "from_forward_address": sum(credit["sender"] == forward_to for credit in rows),
        "senders": sorted({credit["sender"] for credit in rows}),
        "usdc": [str(Decimal(credit["usdc_raw"]).scaleb(-6).quantize(Decimal("0.01"))) for credit in rows],
        "blocks_to_nearest_onward": [min((block - credit["block"] for block in onward), key=abs, default=None)
                                     for credit in rows],
    }


def summarize(report, control_path=None):
    standalone = report["standalone"]
    placebo = standalone["chance_hits"]
    forward_to, rows = classify_candidates(report["pairs"])
    collided = [row for row in rows if row["unrelated"]]
    return {
        "placebo": {"windows": placebo["placebo_windows"], "hits": placebo["placebo_hits"],
                    "mean_hits_per_window": placebo["mean_hits_per_window"]},
        "burns": len(rows), "paired": sum(row["route_credit"] for row in rows),
        "in_band_after_burn": sum(row["in_band_after_burn"] for row in rows),
        "onward_to_forward_address": sum(row["onward_to_forward_address"] for row in rows),
        "burns_with_an_onward_transfer": sum(bool(row["onward_to_forward_address"]) for row in rows),
        "forward_address": forward_to,
        "unrelated_in_band": sum(row["unrelated"] for row in rows),
        "burns_with_no_unrelated_in_band": len(rows) - len(collided),
        "burns_with_unrelated_in_band": len(collided),
        "unrelated_mean_per_window_on_those_burns": str(round(
            Decimal(sum(row["unrelated"] for row in collided)) / len(collided), 1)) if collided else None,
        "unrelated_mean_per_window_all_burns": str(round(
            Decimal(sum(row["unrelated"] for row in rows)) / len(rows), 3)) if rows else None,
        "collided_burns": [{k: row[k] for k in ("burn_block", "gross_usdc", "unrelated")} for row in collided],
        "only_in_band_transfer_burns": standalone["amount_only_unique"],
        "same_wallet_control": burner_credits_from_forward(forward_to, control_path, onward_blocks(report["pairs"], forward_to)),
    }


def main():
    with redirect_stdout(io.StringIO()):
        report = study.report(study.read_pin())
    print(json.dumps(summarize(report), indent=2))


if __name__ == "__main__":
    main()
