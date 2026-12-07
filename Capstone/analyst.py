"""Generate a bounded selection of app-authored facts over an optional API."""
import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

PROVIDERS = {
    "Purdue GenAI Studio": ("https://genai.rcac.purdue.edu/api/chat/completions", "GENAI_API_KEY", "GENAI_MODEL", "qwen3.8:27b"),
    "OpenAI API": ("https://api.openai.com/v1/chat/completions", "OPENAI_API_KEY", "OPENAI_MODEL", "gpt-5-mini"),
}


def select_facts(raw, facts, allowed, *, answer_minimum=1):
    """Only identifiers approved for a section can enter the displayed report."""
    try:
        selected = json.loads(raw)
    except (ValueError, TypeError) as error:
        raise ValueError("The analyst response could not be verified.") from error
    if not isinstance(selected, dict) or selected.keys() != allowed.keys():
        raise ValueError("The analyst response used unexpected sections.")
    seen = set()
    for section, identifiers in selected.items():
        minimum, maximum = (answer_minimum, 4) if section == "Answer" else (1, 3)
        if (not isinstance(identifiers, list) or not minimum <= len(identifiers) <= maximum
                or any(not isinstance(item, str) or item not in allowed[section] or item not in facts
                       for item in identifiers)):
            raise ValueError("The analyst response used unsupported evidence.")
        if len(set(identifiers)) != len(identifiers) or seen.intersection(identifiers):
            raise ValueError("The analyst response repeated evidence. Try again for distinct facts.")
        seen.update(identifiers)
    return {section: [(item, facts[item]) for item in ids] for section, ids in selected.items()}


UNAVAILABLE = "AI unavailable — add GENAI_API_KEY to .env"
RATE_LIMIT = "Rate limit reached (20/min) — wait a minute"
BLOCKED = "The AI's answer was blocked because it used facts not in this case. Try rephrasing."
SELECTION_PROMPT = (
    "Answer the question actually asked. Select the most relevant facts, putting the direct answer first. "
    "A buy or sell question asks about the committee's existing decision and its conditions. "
    "Return JSON with exactly the requested section names and arrays of fact IDs, with no prose. "
    "Answer needs 2–4 IDs. Report sections need 1–3 IDs each. Use each ID at most once. "
    "Include every required fact ID in Answer."
)


class BlockedAnswer(ValueError):
    def __init__(self, replies):
        super().__init__(BLOCKED)
        self.replies = replies


def request_analysis(provider, model, key, question, facts, allowed, *, required=()):
    if not key:
        raise ValueError(UNAVAILABLE)
    endpoint = PROVIDERS[provider][0]
    rejected = []
    for retry in (False, True):
        prompt = SELECTION_PROMPT
        if retry:
            prompt += (
                " The previous response failed validation. Copy only exact IDs from the allowed list "
                "for each section. Do not invent IDs, duplicate them, or add Markdown. "
                "For Answer, start with the required IDs and add only relevant allowed IDs."
            )
        request = Request(endpoint, headers={"Authorization": f"Bearer {key}",
                                             "Content-Type": "application/json"},
                          data=json.dumps({
                              "model": model,
                              ("max_completion_tokens" if provider == "OpenAI API" else "max_tokens"): 900,
                              "messages": [
                                  {"role": "system", "content": prompt},
                                  {"role": "user", "content": json.dumps({"question": question[:500], "facts": facts,
                                                                           "sections": allowed, "required": required})},
                              ],
                          }).encode())
        try:
            with urlopen(request, timeout=35) as response:
                payload = response.read(100000)
        except HTTPError as error:
            status = error.code
            error.close()
            if status == 429:
                raise ValueError(RATE_LIMIT if provider == "Purdue GenAI Studio"
                                 else "Provider rate limit reached — wait a minute") from None
            raise ValueError(f"The AI provider returned HTTP {status}. Check provider access and model configuration.") from None
        except (OSError, URLError, TimeoutError):
            raise ValueError(UNAVAILABLE) from None

        try:
            raw = json.loads(payload)["choices"][0]["message"]["content"]
        except (ValueError, KeyError, IndexError, TypeError):
            raw = payload.decode("utf-8", errors="replace")
        try:
            selected = select_facts(raw, facts, allowed, answer_minimum=2)
            if required and not set(required).issubset(identifier for identifier, _ in selected["Answer"]):
                raise ValueError("The answer did not cite the facts required by this question.")
        except ValueError:
            # Display rejected candidate text only after removing the credential.
            rejected.append(str(raw).replace(key, "[redacted]")[:12000])
        else:
            return selected
    raise BlockedAnswer(rejected)
