# Where I Caught the AI

In the December 1 OpenAI Codex review, the model linked higher payment volume to client incentives. The excerpt supported a volume link. It gave no cash-payment dates and could not establish a cash-flow forecast. The result stays a diligence question. The app checks the quote against the excerpt and asks the user to confirm the interpretation before advancing. [Prompt and response](../evidence/ai-manual-review.json)

The committee report accepts only evidence IDs that the app supplied for the current case. Each figure is inserted by the app. The analyst can select evidence and can still emphasize the wrong fact. The provider, model and date appear beside the result.

In the December 6 Purdue GenAI Studio run, `gemma4:26b-a4b` wrapped its JSON in Markdown fences. The app’s guard rejected the raw reply. Gemma also assumed that Visa increased incentive payments to defend market share. The excerpt links the increase to higher payments volume and leaves Visa’s motive unestablished. The market-share explanation stays a diligence question. [Exact prompt and raw output](validation-and-ai-use.md#model-comparison)

## The agent confused Visa with the portfolio

Codex's Dec 8 Phase 5 checkpoint reported, “Live end-to-end answers for all seven prompts remain open.” Claude's Dec 8 live test surfaced a draft the guard rejected: “The current model values the portfolio at $267.46 per share, and over the next five years it could range from roughly $103,369 on the low end to $140,092 on the high end.”

$267.46 is the model's value per Visa share. The portfolio projections are account balances. The repaired agent labels each figure with its entity and unit, checks the citations sentence by sentence, and retries unsupported sentences. The Dec 9 Purdue evaluation passed manual review on 11 of 12 questions. [Phase 5 checkpoint](rebuild-plan.md#phase-5-checkpoint) · [Live evaluation](../evidence/agent-live-eval.md)


## The Windows launcher failed on a classmate’s machine

The Codex-written PowerShell launcher passed local tests, but Drew Scheiderer’s independent December 10 cold run on Windows 11 Home and PowerShell 5.1 failed at launch. After he installed Python 3.14, the environment and dependencies installed successfully. PowerShell stripped quotes from the inline Python, and the browser never opened. The launcher now calls a Python file directly. Drew reran the repaired launcher on the same Windows laptop and reached Overview in about 10 seconds. [Cold-run report and error](cold-run-record.md)
