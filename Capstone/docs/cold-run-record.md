# Independent cold-run record

Use a different computer and a fresh clone. Follow the README with the provider credentials unset for this run.

## Run 1

- Tester: Drew Scheiderer (Andrew Patrick Scheiderer), FIN 43900 classmate
- Computer: Windows 11 Home laptop, PowerShell 5.1.26100
- Date/time: December 10, 2026, not reported (earlier on December 10, before 2:06 PM ET)
- README section followed: Windows
- Repo version: branch capstone-v2, commit 90e6f57
- Clone: PASS
- run_app.ps1, first two tries: FAIL, "No suitable Python runtime found" (Python 3.14 was not installed yet)
- After installing Python 3.14: virtual environment created and every package installed: PASS
- Launch: FAIL with:

```text
    File "<string>", line 8
      env_file = Path(.env)
                      ^
  SyntaxError: invalid syntax
```

- App never opened; no Overview screenshot.
- Tester's diagnosis: Windows PowerShell 5.1 strips double quotes from the -c code passed to python.exe; fix by moving that code into a .py file run as `& $python run_app.py @args`, or by using only single quotes.
- AI help disclosed by the tester: Claude Code read run_app.ps1 to check it was safe, installed Python 3.14.10 through winget, and diagnosed the error. The tester typed every cold-run command himself.

## Run 2 (after fix)

- Tester name: Drew Scheiderer (Andrew Patrick Scheiderer)
- Computer and operating system: Windows 11 Home laptop, PowerShell 5.1.26100, Microsoft Edge
- Date, local time and time zone: December 10, 2026, 3:37 PM ET
- Exact README section followed: Windows (git pull, then powershell -NoProfile -ExecutionPolicy Bypass -File .\run_app.ps1)
- Repo branch and commit: capstone-v2 after git pull; commit not reported by the tester (capstone-v2 head at that time was bc24f27)
- Time from launch command to first render: about 10 seconds
- Error text: none ("everything was normal")
- AI help disclosed by the tester: none reported
- Steps: Install or locate Git and Python — PASS (Python 3.14 installed during Run 1); Clone/pull — PASS; Enter Capstone directory — PASS; Environment and dependencies — PASS; Launch Streamlit — PASS; Open Overview — PASS; Visa base value $267.46 — PASS; Visa ceiling 0.0% — PASS; Portfolio return 7.50% — PASS; Portfolio volatility 6.80% — PASS
- Evidence: the screenshot at evidence/cold-run/drew-run2-overview.png

![Drew's passing Windows Run 2 Overview in Microsoft Edge](../evidence/cold-run/drew-run2-overview.png)
