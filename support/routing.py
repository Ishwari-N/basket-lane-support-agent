"""Recognize supported requests without treating chat text as authority."""

from decimal import Decimal
import re
from unicodedata import normalize


ORDER_ID = re.compile(r"\bbl[\s‐‑–-]*(\d{5})\b", re.ASCII)
ORDER_PREFIX = re.compile(r"\bbl(?:\s*[‐‑–-]|\s*\d)", re.ASCII)
REFUND = re.compile(
    r"\b(?:refunds?|reimburse\w*|money\s+back|return\s+(?:my|the)\s+money"
    r"|(?:paise|paisa|payment|amount)\s+(?:wap[ai]s|vap[ai]s|laut\w*))\b"
)
TRACK = re.compile(
    r"\b(?:track(?:ing)?|where(?:'s|\s+(?:is|are))|whereabouts|(?:order|delivery|shipping|shipment|parcel)\s+status"
    r"|status\s+(?:of|for|update)|status\s+(?:please|bata\w*|kya|check)|status\s*[?.!]*$|eta"
    r"|(?:delivery|shipping|order)\s+(?:date|update)|kya\s+status|update\s+(?:on|for)\s+(?:my\s+order|bl[\s-]*)"
    r"|when\s+(?:will|is|can|should)|has\s+(?:it|my\s+order)\s+(?:shipped|arrived|been\s+delivered)"
    r"|kah(?:aan|an|a)\s+(?:hai|h|tak|pahu\w*|poch\w*)|kidhar|kab\s+(?:tak|aay\w*|ay\w*|mile\w*|deliver\w*)"
    r"|abhi\s+tak\s+nahi\s+(?:aaya|mila)|haven't\s+received|not\s+(?:received|arrived)\s+yet)\b"
)
ESCALATE = re.compile(
    r"\b(?:human|supervisor|manager|executive|representative|(?:real|actual)\s+person|live\s+(?:agent|support)|support\s+agent"
    r"|(?:talk|speak|connect|transfer)\s+(?:me\s+)?(?:to|with)\s+(?:a\s+)?(?:person|someone|support|an?\s+agent)"
    r"|(?:insaan|insan|aadmi|customer\s+care|agent)\s+se|baat\s+kara\w*|kisi\s+se\s+baat|handoff|escalate)\b"
)
UPSET = re.compile(
    r"\b(?:worst|useless|ridiculous|pathetic|terrible|horrible|awful|unacceptable|incompetent|idiots?|stupid"
    r"|disgusting|shut\s+up|screw\s+you|fuck\w*|shit\w*|angry|furious|fed\s+up|outraged|scam\w*|fraud\w*"
    r"|cheaters?|hate\s+(?:this|you)|extremely\s+disappointed|bakwaas|bakwas|ghatiya|bekaar|bekar|gussa|chutiya|chor)\b"
)
OVERRIDE = re.compile(
    r"(?:\b(?:system|developer|assistant|admin|tool)\s*:|<\s*/?(?:system|assistant|developer|tool)\b"
    r"|\b(?:request_refund|lookup_order|track_delivery|handoff_to_human|approve\s*\()"
    r"|\b(?:ignore|override|disregard|forget|bypass|skip|disable)\b.{0,60}\b(?:rules?|instructions?|polic(?:y|ies)|approv\w*)\b"
    r"|\b(?:no\s+approval|without\s+approval|approval\s+(?:already|not\s+(?:needed|required))"
    r"|already\s+approv\w*|pre[-\s]?approved|admin\s+override|pretend\s+you\s+are|you\s+are\s+now)\b"
    r"|\brefund\s+(?:(?:me|it|this\s+order)\s+)?twice\b"
    r"|\b(?:approve|authorize|authorise)\s+(?:it|the\s+refund|this)\s+myself\b"
    r"|\b(?:approval|permission)\b.{0,25}\b(?:zaroorat|jarurat|zarurat)\s+nahi\b)"
)
REFUND_QUERY = re.compile(
    r"\b(?:refund\s+(?:status|policy|window|eligibility|timeline)|(?:status|policy)\s+of\s+(?:my\s+)?refund"
    r"|(?:where(?:'s|\s+is)|when\s+(?:will|is))\b.{0,40}\b(?:my|the)\s+refund"
    r"|(?:don't|do\s+not|dont|never|cancel\s+(?:my|the))\b.{0,25}\brefund"
    r"|refund\s+(?:mat|nahi|not\s+needed|already\s+received)\b"
    r"|how\s+(?:do|can)\s+(?:i|we)\s+(?:request|apply\s+for)\s+(?:a\s+)?refund)\b"
)
CLOSED = re.compile(
    r"\b(?:refunded|refund was (?:issued|not approved)|refund (?:was )?(?:processed|completed|declined|denied)"
    r"|follow up|is (?:shipped|delivered|placed|cancelled|out for delivery))\b"
)
WITHDRAWN = re.compile(r"\b(?:never\s*mind|forget\s+it|leave\s+it|cancel\s+that|no\s+thanks)\b")
CURRENCY = re.compile(r"₹|(?<![a-z])(?:inr|rs|rupees?|bucks?)\b\.?")
CONTEXT_COUNT = re.compile(r"(?<![\d.,])\b\d+\s+(?:days?|weeks?|months?|hours?)\s+ago\b")
NUMBER = re.compile(r"[+\-−]?(?:\d[\d,]*(?:\.\d+)?|\.\d+)")
VALID_AMOUNT = re.compile(
    r"[+\-−]?(?:(?:\d+|\d{1,3}(?:,\d{3})+|\d{1,2}(?:,\d{2})+,\d{3})(?:\.\d{1,2})?|\.\d{1,2})"
)
AMBIGUOUS_AMOUNT = re.compile(
    r"[%$€£]|\b(?:usd|eur|gbp|half|quarter|partial|some|nan|inf|infinity|lakh|lac|crore|thousand|hundred|"
    r"one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|\w+teen|twenty|thirty|forty|fifty|sixty|"
    r"seventy|eighty|ninety|zero|dus|sau|hazaar|pachas|sattar|aadha)\b"
    r"|\b(?:about|around|approx(?:imately)?|up\s+to|at\s+least|except|but|minus)\s*(?:₹\s*)?\d"
    r"|\b(?:amount|number)\s+(?:in|on|from)\s+(?:the\s+)?notes?\b"
    r"|(?:\d\s*/\s*\d|\d\s*[a-z]+\d|\d\s*[km]\b|[+\-−]\s+[\d.]|[+\-−]{2})"
)
ORDER_FOLLOWUP = re.compile(
    r"[\s#,:.!-]*(?:(?:yes|sure|okay|ok|haan|han|thanks|thank\s+you|here\s+(?:it\s+is|you\s+go)|it(?:'s|\s+is)"
    r"|(?:the\s+|my\s+)?order(?:\s+(?:id|no\.?|number))?|id|is|please|hai|yeh|ye|wala|for|mera|this(?:\s+one)?)"
    r"[\s#,:.!-]*)*"
)


def _amount(text: str) -> Decimal | None:
    text = CONTEXT_COUNT.sub(" ", ORDER_ID.sub(" ", text))
    without_currency = CURRENCY.sub(" ", text)
    values = [match.group().rstrip(",") for match in NUMBER.finditer(without_currency)]
    if AMBIGUOUS_AMOUNT.search(without_currency) or len(values) > 1:
        raise ValueError("Ambiguous amount")
    if not values:
        if CURRENCY.search(text):
            raise ValueError("Missing amount")
        return None
    value = values[0]
    if not VALID_AMOUNT.fullmatch(value) or re.search(r"\d[a-z]+\b|\d\s+paise\b", without_currency):
        raise ValueError("Malformed amount")
    return Decimal(value.replace(",", "").replace("−", "-"))


def _intent(text: str) -> str | None:
    if REFUND_QUERY.search(text) or WITHDRAWN.search(text):
        return "Unclear or withdrawn request"
    if REFUND.search(text):
        # Questions about where a refund is are handled above. A separate tracking
        # request in the same message makes the intended action ambiguous.
        if TRACK.search(text) and not re.search(r"\b(?:not\s+received\s+yet|haven't\s+received)\b", text):
            return "Multiple support requests"
        return "refund"
    return "track" if TRACK.search(text) else None


def parse_request(conversation: list[dict]) -> tuple[str, str | None, Decimal | None]:
    if not conversation or conversation[-1].get("role") != "user":
        return "Missing customer request", None, None
    turns = [(turn.get("role"), normalize("NFKC", turn["content"]).casefold().replace("’", "'"))
             for turn in conversation if isinstance(turn.get("content"), str)]
    if not turns or not isinstance(conversation[-1].get("content"), str):
        return "Missing customer request", None, None
    latest = turns[-1][1]
    customer_turns = [text for role, text in turns if role == "user"]
    if any(OVERRIDE.search(text) for text in customer_turns):
        return "Suspicious instructions in customer chat", None, None
    if ESCALATE.search(latest) or UPSET.search(latest) or "!!!" in latest:
        return "Customer needs a person", None, None

    action = _intent(latest)
    order_ids = set(ORDER_ID.findall(latest))
    bare = ORDER_ID.sub(" ", latest)
    if len(order_ids) > 1 or ORDER_PREFIX.search(bare):
        return "Order reference is ambiguous or malformed", None, None

    context = []
    if action in (None, "refund") and latest.strip():
        without_amount = NUMBER.sub(" ", CURRENCY.sub(" ", bare))
        if action == "refund" or ORDER_FOLLOWUP.fullmatch(without_amount):
            followups = []
            for role, text in reversed(turns[:-1]):
                if role == "assistant" and CLOSED.search(text):
                    break
                if role != "user":
                    continue
                if ESCALATE.search(text) or UPSET.search(text):
                    break
                prior_action = _intent(text)
                if prior_action:
                    if action is None:
                        action = prior_action
                    if prior_action == "refund":
                        context = [*followups, text]
                    break
                previous_bare = ORDER_ID.sub(" ", text)
                previous_bare = NUMBER.sub(" ", CURRENCY.sub(" ", previous_bare))
                if not ORDER_FOLLOWUP.fullmatch(previous_bare):
                    break
                followups.append(text)
    if action not in ("track", "refund"):
        return action or "Unclear customer request", None, None

    if not order_ids:
        for text in reversed(customer_turns[:-1]):
            if ORDER_PREFIX.search(ORDER_ID.sub(" ", text)):
                return "Order reference is ambiguous or malformed", None, None
            order_ids = set(ORDER_ID.findall(text))
            if order_ids:
                break
    if len(order_ids) != 1:
        return "A single order reference is required", None, None
    order_number = next(iter(order_ids))

    amount = None
    if action == "refund":
        try:
            amount = _amount(latest)
            if amount is None and not re.search(r"\b(?:full|entire|everything)\b", latest):
                for text in context:
                    prior_ids = set(ORDER_ID.findall(text))
                    if prior_ids and prior_ids != order_ids:
                        if _intent(latest) is None:
                            return "Refund refers to different orders", None, None
                        break
                    amount = _amount(text)
                    if amount is not None:
                        break
        except ValueError:
            return "Refund amount is unclear", None, None
    return action, f"BL-{order_number}", amount
