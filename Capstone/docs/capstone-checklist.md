# FIN 43900 Capstone Checklist

Build one Python web app a stranger can run from the README. A material output of the corporate-finance model must change an investment calculation or rule. Show the handoff, what happens when the models disagree or a shared input fails, and how the result informs both an investment action and a vote to approve, revise, defer, or reject the system for decision use.

## Evidence to Submit December 10

Use the Brightspace assignment header for the enforced time. The syllabus lists Thursday, December 10 and 400 points. Publish an accessible GitHub repository and submit the manifest and matching Markdown documents in Brightspace.

| Item | Required evidence |
| --- | --- |
| `README.md` | Explain the decision and audience, source dates, limitations, repository map, setup, and launch. Open with AI use and ownership/education statements. |
| Runnable app and environment | Python web app, dependency file, named empty credential variables in `.env.example` when applicable, and visible executed output. |
| `docs/decision-memo.md` | Concise committee memo with both recommendations, conditions, limitations and reversal triggers. Open with the two disclosure statements. |
| `docs/validation-and-ai-use.md` | Dated sources, pass/fail evidence, limits, AI tool/model/date and disposition, one documented challenge to the in-system AI output, cross-component check and Locked Changed-Input Record. |
| Video 1 and `docs/transcript-video-1.txt` | Up to 6:00. Explain how you built with AI, show a meaningful use and how you evaluated or corrected it. |
| Video 2 and `docs/transcript-video-2.txt` | Up to 10:00. Walk through the code and model handoff, AI guard, validation and reproducibility. |
| Video 3 and `docs/transcript-video-3.txt` | Up to 8:00. Open with the live app. Present the action and the vote on system use, the limits, and reversal triggers. |
| `docs/launch-post.md` | About 800 words, Substack-ready. Open with the two disclosures. Publishing is optional. |
| Brightspace manifest | Stable GitHub links for repository artifacts, YouTube links for videos, titles, times, timestamp indices, access and frozen-file checks, launch post and AI file/function with validation pointer. Local convention is `docs/manifest.md`. |

For all three videos, use public or unlisted YouTube, show your face, enable transcripts, and attach transcripts or link them in the repo. Open with which AI you used and how, and that the analysis and decision are yours and the work is educational, not investment advice.

## Edition A and Edition B

Edition A is the earlier personal baseline. Edition B is the later AI-assisted version for comparison. The capstone brief says exactly:

> Edition A and Edition B are yours to keep and compare; neither is submitted.

The submission architecture's November 10 owner ruling says:

> "edition A and edition B are for students themselves to keep and compare, no submission required for project 2 and capstone".

The syllabus copy describes a general checkpoint. The later capstone-specific ruling removes the checkpoint and research-evolution manifest row. The materials inspected specify no separate capstone Edition A submission or due date. If a personal baseline was missed, ask Dr. Z whether he wants a dated retrospective for your own comparison. Preserve the real timeline.

## Ranked Tiers

The saved capstone brief states: “Ranked tiers will be announced before the capstone opens.” The saved materials do not establish the rank names or exact cutoff for the highest rank. The shared rubric evaluates decision usefulness, finance and data quality, AI use, validation and reproducibility, and communication and ownership. Ask for the current ranked-tier page before relying on a cutoff.

## Locked Changed-Input Record

With AI closed, choose a material change you have not seen tested. Write the exact input, old and new values with units, finance reasoning, expected direction, and expected effect on the decision. Record the timestamp and starting code commit. Commit and publish the unchanged prediction on GitHub before running. Run with AI closed. Preserve before/after output, actual direction, actual decision effect, and an explanation for surprises or for an unchanged action. Keep the original prediction intact.

The in-app AI component must do work the calculations cannot, have an output guard, and have a documented challenged or corrected result. The course specifies Purdue GenAI Studio's free API and accepts a manual protocol if access fails. Preserve the exact prompt, pasted response and validation for that route.

| Item | Owner | Needed by | Status |
| --- | --- | --- | --- |
| Explain how AI, corporate finance and investing connect and where the work needs guidance | AI-allowed preparation, I present | Dec 1 | Class brief |
| README-startable version and live changed-input demo | AI-allowed build, I present | Dec 3 | Demonstrate a development input |
| Consult on weak evidence, AI challenge and portfolio limits | AI-allowed preparation, I attend | Dec 8 | Consultation studio |
| Mandate, investment action, system vote and reasons | HUMAN-ONLY | Dec 10 | [Recorded in the decision memo](decision-memo.md#committee-decision) |
| Locked prediction and AI-off run | HUMAN-ONLY | Dec 10 | Done — see lab/prediction.md |
| Memo, validation, launch post and manifest assembly | AI-allowed with human decisions | Dec 10 | See repository documents |
| Three recordings and corrected transcripts | HUMAN-ONLY narration, AI-allowed transcript cleanup | Dec 10 | [Recorded and linked](manifest.md) |
| Brightspace submission | HUMAN-ONLY | Dec 10 | Pending |

December 1 discussion covers the AI, finance and investment links and the questions keeping you from finishing. December 3 demonstration starts the app from the README and changes a material development input live. Keep the locked input separate. These studio prompts follow the assignment brief I supplied.

[Capstone brief](https://github.com/CinderZhang/FIN43900-Fall2026/blob/main/projects/capstone-integrated-financial-analysis-system.md) · [Student checklist](https://github.com/CinderZhang/FIN43900-Fall2026/blob/main/projects/major-project-student-checklist.md) · [Submission architecture](https://github.com/CinderZhang/FIN43900-Fall2026/blob/main/PROJECT-SUBMISSION-ARCHITECTURE.md)

Course repository snapshot reviewed at `bb73c5f`. Week 15 also calls for a claim-to-source evidence graph, an interface audit, one end-to-end change test, three prioritized failure modes, and a README-only cold-run record. Its separate 15-minute AI-closed fresh-case activity is formative. Dec 8 focuses on the weakest evidence. Dec 10 focuses on links, transcripts, access and the Brightspace receipt. [Week 15 handout](https://github.com/CinderZhang/FIN43900-Fall2026/blob/main/lessons/week-15/student-handout.md) · [Week 16 studios](https://github.com/CinderZhang/FIN43900-Fall2026/blob/main/lessons/week-16/capstone-submission-week.md)
