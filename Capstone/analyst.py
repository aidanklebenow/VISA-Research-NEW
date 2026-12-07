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


def request_analysis(provider, model, key, question, facts, allowed):
    endpoint = PROVIDERS[provider][0]
    request = Request(endpoint, headers={"Authorization": f"Bearer {key}",
                                         "Content-Type": "application/json"},
                      data=json.dumps({
                          "model": model,
                          ("max_completion_tokens" if provider == "OpenAI API" else "max_tokens"): 500,
                          "messages": [
                              {"role": "system", "content": "Return JSON with exactly the requested section names. Answer must select 2–4 allowed fact IDs that best explain the question. For reports, select 1–3 allowed IDs per section. Include applicable limits in risk coverage by choosing the provided risk facts. Use each ID at most once across the entire response. Add no prose."},
                              {"role": "user", "content": json.dumps({"question": question[:500],
                                                                       "facts": facts, "sections": allowed})},
                          ],
                      }).encode())
    try:
        with urlopen(request, timeout=35) as response:
            raw = json.loads(response.read(100000))["choices"][0]["message"]["content"]
    except HTTPError as error:
        rate_limit = " (" + ("20 requests per minute" if provider == "Purdue GenAI Studio" else "provider limit") + ")"
        raise ValueError(f"AI rate limit reached{rate_limit}. Wait a minute and try again." if error.code == 429
                         else "AI unavailable — check provider access and model configuration.") from None
    except (URLError, TimeoutError, ValueError, KeyError, IndexError, TypeError):
        raise ValueError("AI unavailable — the provider did not return a usable response.") from None
    return select_facts(raw, facts, allowed, answer_minimum=2)
