# LIS Patient Portal

A read-only English and Bisaya mobile demo using fictional laboratory reports. No database, SMS, camera or API credentials are required.

## Live preview in VS Code

Open **lis_patient_mobile** as the workspace folder. Use Python 3.13. In the VS Code PowerShell terminal, run the following commands for a fresh installation.

```powershell
py -3.13 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\flet.exe run -d main.py
```

With the supplied Windows environment already installed, use **Ctrl+Shift+B** to launch the preview. The default build task runs the last command. Save any project Python module to reload. Stop with Ctrl+C. With an activated environment, `flet run main.py` watches the entry file.

On macOS or Linux, use the following commands.

```sh
python3.13 -m venv venv
venv/bin/python -m pip install -r requirements.txt
venv/bin/flet run -d main.py
```

The desktop app lays out a **390 × 844** logical viewport. On smaller displays it scales down to fit the window. Flet 1.1.4 with its desktop and CLI extras is the only direct dependency. See [Flet hot reload](https://flet.dev/docs/cli/flet-run/).

## Try both reports

| Registration | Birth year | What to expect |
|---|---|---|
| 1001 | 1997 | Released CBC, 13 results, 2 low and 1 high |
| 1002 | 1992 | Processing sample with an estimated release and no results |

Tap either demo row to fill the fields. **Scan Lab Report QR (Demo)** fills 1001 without opening the camera or submitting the form. Tap **View report**. Use **Status**, **Results** and **Guidance**, switch languages in the header, or sign out with the exit icon. Dates reflect the sample reports. Collection and receipt for 1001 have no supplied time.

[Login](screenshots/login.png) · [Status](screenshots/status.png) · [Flagged results in Bisaya](screenshots/bisaya.png) · [Guidance](screenshots/english-guide.png) · [Processing](screenshots/processing.png)

## Scope and checks

Registration and year simulate verification only. Use fictional data exclusively. The final diagnosis must be confirmed by the attending physician. The bilingual wording is a draft for clinical, language and ethics review. No committee approval of this exact text is asserted.

The lab’s supplied values, flags and units are preserved. General explanations draw on MedlinePlus on [white cell differentials](https://medlineplus.gov/ency/article/003657.htm) and [red blood cell indices](https://medlineplus.gov/lab-tests/red-blood-cell-rbc-indices/). These links are for reviewers. The app does not fetch them.

`mock_data.lookup()` returns an immutable report and removes unreleased values. A future REST service must authenticate the patient and enforce ownership, consent and release checks on the server. Run `.\venv\Scripts\python.exe -m unittest -v` on Windows or `venv/bin/python -m unittest -v` on macOS or Linux.
