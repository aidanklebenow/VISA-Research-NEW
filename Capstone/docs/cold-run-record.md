# Independent cold-run record

Use a different computer and a fresh clone. Follow the README with the provider credentials unset for this run.

## Run 1

- Tester: Drew Scheiderer (Andrew Patrick Scheiderer), FIN 43900 classmate
- Computer: Windows 11 Home laptop, PowerShell 5.1.26100
- Date/time: December 10, 2026, [TIME — AIDAN TO CONFIRM] ET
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

| Field | Entry |
| --- | --- |
| Tester name | |
| Computer and operating system | |
| Date, local time and time zone | |
| Exact README section followed | |
| Repo branch and commit | |
| Tester diagnosis | |
| AI help disclosed by the tester | |
| Time from launch command to first render | |
| Error text, if any | |

| README step | Pass or fail | Error text or notes |
| --- | --- | --- |
| Install or locate Git and Python | | |
| Clone the repository | | |
| Enter Capstone directory | | |
| Create or use the environment and install dependencies | | |
| Launch Streamlit | | |
| Open Overview in a browser | | |
| Confirm Visa base value $267.46 | | |
| Confirm Visa ceiling 0.0% | | |
| Confirm portfolio return 7.50% | | |
| Confirm portfolio volatility 6.80% | | |
