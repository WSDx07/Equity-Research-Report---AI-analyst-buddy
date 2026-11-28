# Equity Research Desk

A local Python app for an equity research workflow. It collects SEC filings, calculates selected financial measures, asks a Purdue GenAI Studio model to draft research sections, runs a verifier, prepares a worksheet, and saves a final report.

The app has a local browser page and a command-line entry point. A normal ticker run needs a working internet connection, a Purdue GenAI Studio API key, and an SEC User-Agent value. Live runs make SEC and model requests. These requests may count against your plan.

## Start here: Windows

Follow these steps from a new clone. Run every PowerShell command from the repository folder unless a step says otherwise.

### 1. Get the project

If Git is installed, clone the team repository:

~~~powershell
git -c core.longpaths=true clone https://github.com/WSDx07/Equity-Research-Report---AI-analyst-buddy.git
Set-Location .\Equity-Research-Report---AI-analyst-buddy
git config core.longpaths true
~~~

The long-path setting is local to this repository. It is needed because the project contains deeply nested saved-run files. If Git is not installed, open the [team repository](https://github.com/WSDx07/Equity-Research-Report---AI-analyst-buddy), select **Code**, select **Download ZIP**, and extract the ZIP into a short folder such as C:\src. Then open PowerShell in the extracted repository folder.

Confirm that this folder contains files such as README.md, requirements.txt, desk_ui.py, and one_desk.py:

~~~powershell
Get-ChildItem
~~~

### 2. Install Python 3.12

The project uses Python 3.12. Install a Python 3.12.x release from [Python.org for Windows](https://www.python.org/downloads/windows/). In the installer, enable the Python Launcher for Windows if the installer offers that option. The Python launcher lets you select Python 3.12 when another Python version is also installed. See the [Python 3.12 Windows instructions](https://docs.python.org/3.12/using/windows.html).

Open a new PowerShell window so it sees the completed installation. Return to the repository folder. For example, replace the path below with the folder where you cloned or extracted the project:

~~~powershell
Set-Location "C:\path\to\Equity-Research-Report---AI-analyst-buddy"
py -3.12 --version
~~~

The output must start with Python 3.12. If PowerShell says that py is not recognized, install Python 3.12 again and enable its launcher. You can also use the full path to python.exe. For the standard per-user installer location, try:

~~~powershell
$python312 = "$env:LocalAppData\Programs\Python\Python312\python.exe"
& $python312 --version
~~~

If Python is installed in a different folder, change the value of $python312 to that installation's full path.

### 3. Create the project environment and install packages

The virtual environment keeps this project's packages separate from other Python projects. Use the Python 3.12 launcher:

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe --version
~~~

The last command should show Python 3.12. Use .\.venv\Scripts\python.exe for the commands in this README. You do not need to activate the environment.

If py is unavailable but the full path worked in Step 2, create the environment with that same interpreter instead:

~~~powershell
$python312 = "C:\full\path\to\python.exe"
& $python312 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
~~~

Replace C:\full\path\to\python.exe with the actual path to your Python 3.12 executable.

### 4. Create and fill in the private settings file

Copy the example settings file, then open the copy in Notepad:

~~~powershell
Copy-Item .env.example .env
notepad .env
~~~

Set the two required values:

Replace the value after each equals sign. Keep each setting on one line.

| Setting | Required? | What to enter |
| --- | --- | --- |
| PURDUE_API_KEY | Yes | Your private API key from Purdue GenAI Studio. |
| SEC_USER_AGENT | Yes | Your name and a working email address, for example: Your Name your.name@university.edu. |

To create a Purdue GenAI Studio API key, sign in with an active account, open your account menu, select **Settings**, then **Account**, and expand **API Keys**. Create a key and copy it into PURDUE_API_KEY. See the [Purdue GenAI Studio API guide](https://docs.rcac.purdue.edu/services/genai/api/). If you cannot access GenAI Studio or create a key, request access from the course or service administrator. The app cannot create an API key for you.

The SEC User-Agent identifies your requests to SEC data services. Use your name and email address. See [SEC guidance for accessing EDGAR data](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data).

The other settings in .env.example are optional for the standard ticker run:

| Setting | When to use it |
| --- | --- |
| PURDUE_MODEL | Leave blank to use the app default, gpt-oss:120b. If that model is not available to your account, enter a model ID available to you in GenAI Studio. See [Purdue hosted models](https://docs.rcac.purdue.edu/services/genai/models/). |
| FINDATA_API_KEY | Optional Financial Datasets cross-check. Without it, the report records that this cross-check is unavailable. |
| LSEG_APP_KEY | Optional LSEG Workspace access for price-related features. A normal ticker run does not require it. See Optional: install LSEG Workspace and its Python library below. |
| OPENAI_API_KEY | Only for the separate research_analyst.py script. The standard app does not require it. |

Keep .env private. Do not paste keys into chat, reports, screenshots, or source files. Git ignores .env, but still check before sharing or publishing files.

### 5. Start the browser app

Start the local app with:

~~~powershell
.\.venv\Scripts\python.exe desk_ui.py
~~~

The terminal prints the local address and the app tries to open it in your browser. If it does not open, go to:

~~~text
http://127.0.0.1:8765/
~~~

In the **Ticker or screen** field, enter a ticker such as MSFT, then select **Run the joined desk**. If you enter screen, the seeker runs and the desk uses its top-ranked ticker when one is established. Keep the PowerShell window open while the app works. The server is available on this computer only. Press Ctrl+C in the PowerShell window to stop it.

### Command-line option

You can run the same joined desk without opening the browser:

~~~powershell
.\.venv\Scripts\python.exe one_desk.py MSFT
~~~

Replace MSFT with the ticker you want. The word screen starts the optional spinoff screening workflow:

~~~powershell
.\.venv\Scripts\python.exe one_desk.py screen
~~~

To set a different screen start date, replace the example date with a date in YYYY-MM-DD format:

~~~powershell
.\.venv\Scripts\python.exe one_desk.py screen --screen-start "YYYY-MM-DD"
~~~

A screen can take much longer than a ticker run. Price-related screen results may be unavailable without LSEG Workspace access.

### Extra feature: bond repayment-risk lens

To assess an issuer's ability to service its debt from SEC filings, choose **Bond repayment risk** in the browser, or run:

~~~powershell
.\.venv\Scripts\python.exe one_desk.py bond MSFT
~~~

Replace `MSFT` with the issuer ticker. This lens collects the latest available 10-K and 10-Q, calculates compatible debt, net debt, and interest-coverage measures when their inputs are present, and asks the configured Purdue model to interpret selected filing lines. Each displayed model claim must pass an exact quote and line check. The run is saved under `one_desk_runs` with its filings, facts, calculations, evidence, model audit, and `bond_risk_report.md`. You can reopen saved bond reports in the browser.

This report assesses the issuer, not a specific bond. It does not provide bond prices, yields, ratings, credit advice, or a recommendation to trade. Missing inputs remain unavailable. Maturity dates and bond terms appear only when a filing excerpt supports them.

## What happens during a ticker run

For a ticker, the joined desk runs the agent team, worksheet, and final report hook. It may also use the latest saved spinoff registry. The app saves each run in a new folder under one_desk_runs. The folder name begins with the ticker and includes the run time.

Look for final_report.md in that run folder. The folder also contains the team report, worksheet, verifier output, inputs, and run.json. In the browser, use **Saved report and worksheet** and **Open saved run** to reopen a saved result. If a pipeline step fails, the app stops and preserves the run folder and failure details. Read the terminal output and run.json to see which step failed.

The hook checks selected report and worksheet claims. It does not prove that every claim is correct. Review the report, filing citations, units, dates, and verifier findings before using it. A recommendation is not evidence that it will outperform a benchmark.

Model stages can take several minutes. Keep the terminal open and wait for the final report path and the hook result. CrewAI may ask whether to share an execution trace. A trace can include prompts, inputs, and outputs. The default answer is No; leave it unanswered or choose N to keep it local. Choosing Y uploads the trace to CrewAI.

## Optional: install LSEG Workspace and its Python library

Skip this section for a standard ticker report. The joined screen uses LSEG for price lookups. Price-based worksheet comparisons also need LSEG data. Without LSEG access, those values can be unavailable and screened names can remain unranked.

This project uses the LSEG desktop session. The LSEG Workspace desktop app must be installed, signed in, and running on the same computer as the Python app. Workspace in a web browser is not enough for this connection. See LSEG's [Data Library session guide](https://developers.lseg.com/en/article-catalog/article/configuration-process).

### 1. Get LSEG Workspace Desktop

Use LSEG's [Workspace download page](https://www.lseg.com/en/data-analytics/products/workspace/download-workspace) to download and install Workspace for Windows or macOS. Sign in with an account that has Workspace Desktop and the required data permissions. Desktop access depends on your organization's LSEG subscription. If you cannot download or sign in, ask your school's LSEG administrator or account contact. A web-only Workspace account does not satisfy this app's desktop-session requirement.

### 2. Create an LSEG App Key

Open Workspace Desktop and sign in. Search for APPKEY and open App Key Generator. Register an app key for the LSEG Data Platform/Data Library. If the generator asks which API to register, choose the EDP API option. See LSEG's [App Key steps](https://community.developers.lseg.com/discussion/133019/how-to-get-app-key/p1) and [Python quick-start guide](https://developers.lseg.com/en/api-catalog/lseg-data-platform/lseg-data-library-for-python/quick-start/getting-started-with-python). If APPKEY is unavailable or your account cannot register a key, ask your LSEG administrator. Do not send the key to anyone or add it to source code.

### 3. Install the Python library in the separate LSEG environment

Do not install lseg-data in the main .venv. The joined desk checks a separate environment at this path, and the separate environment keeps LSEG packages apart from the main app's packages.

From PowerShell, create and install the separate environment:

~~~powershell
$lsegEnv = Join-Path $env:USERPROFILE ".codex\venvs\us-spinoff-lseg"
py -3.12 -m venv $lsegEnv
$lsegPython = Join-Path $lsegEnv "Scripts\python.exe"
& $lsegPython -m pip install --upgrade pip
& $lsegPython -m pip install lseg-data
& $lsegPython -c "import lseg.data as ld; print(ld.__version__)"
~~~

The last command should print the installed library version. If py is not available, create the environment with your Python 3.12 executable's full path. For the standard per-user installation, use:

~~~powershell
$python312 = "$env:LocalAppData\Programs\Python\Python312\python.exe"
& $python312 -m venv $lsegEnv
~~~

If Python is installed in a different folder, set $python312 to that full path.

The LSEG library is a separate pip package named lseg-data. See LSEG's [installation and troubleshooting guide](https://developers.lseg.com/en/article-catalog/article/troubleshooting-workspace-session-connections--part-2--verifying).

### 4. Add the App Key to .env

Open .env in Notepad and set LSEG_APP_KEY to the key you created:

~~~text
LSEG_APP_KEY=your_private_app_key
~~~

Replace the example value with your key. Keep the key private. Do not commit .env.

### 5. Run the screen

Start Workspace Desktop and sign in before starting a screen. Then run the joined desk from the browser page with screen, or use:

~~~powershell
.\.venv\Scripts\python.exe one_desk.py screen
~~~

The report states which price source and assumptions it used. Connecting to LSEG does not independently verify that an instrument is regular-way or that a price field is an exchange-official close. Review the report's source notes.

On macOS, create the same separate environment under your home folder:

~~~bash
lseg_env="$HOME/.codex/venvs/us-spinoff-lseg"
python3.12 -m venv "$lseg_env"
"$lseg_env/bin/python" -m pip install --upgrade pip
"$lseg_env/bin/python" -m pip install lseg-data
"$lseg_env/bin/python" -c "import lseg.data as ld; print(ld.__version__)"
~~~

The LSEG download page provides desktop installers for Windows and macOS. This project's integration uses a desktop Workspace session; Linux is not listed as a supported desktop installation in that download page.

## Optional: replay a saved run

Replay checks saved outputs. It does not fetch new filings or make a new research run. Replace PASTE_RUN_FOLDER with the exact folder name inside one_desk_runs:

~~~powershell
.\.venv\Scripts\python.exe one_desk.py --replay ".\one_desk_runs\PASTE_RUN_FOLDER"
~~~

To check an edited copy of a final report, first copy final_report.md to seeded-copy-final-report.md inside the same run folder. Then run:

~~~powershell
.\.venv\Scripts\python.exe one_desk.py --check-copy ".\one_desk_runs\PASTE_RUN_FOLDER\seeded-copy-final-report.md"
~~~

Replay and copy checks use saved files. They do not establish that a live run succeeds.

## Troubleshooting

### py is not recognized, or it starts the wrong Python version

Install Python 3.12 and enable the Python Launcher for Windows. Check the available installations with:

~~~powershell
py -0p
py -3.12 --version
~~~

If the launcher is not available, set $python312 to the full path of the Python 3.12 executable and use it to create .venv, as shown in Step 3. Always use .\.venv\Scripts\python.exe after creating the environment.

### Git reports that a file name is too long

Use the clone command in Step 1, which enables Git's long-path support for the clone. If you downloaded the ZIP instead, extract it to a shorter path such as C:\src\Equity-Research-Report---AI-analyst-buddy.

### A package such as crewai is missing

Install the project requirements using the virtual-environment interpreter:

~~~powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
~~~

Do not use a different system Python to run the app. A different interpreter may not have the project packages installed.

### The app says PURDUE_API_KEY is missing, invalid, or unauthorized

Open .env and check that PURDUE_API_KEY contains your current key. Do not include placeholder text or angle brackets. If the key is rejected, create or verify the key in GenAI Studio. If you set PURDUE_MODEL, check that its model ID is available to your account.

### SEC requests fail

Check that SEC_USER_AGENT has your name and a working email address. Confirm that the computer has internet access. If the request still fails, read the error in the terminal and retry later.

### The browser page does not open

Leave the server running in PowerShell and open http://127.0.0.1:8765/ yourself. If another program is already using port 8765, stop that program and start the app again.

### A run failed partway through

Do not delete the run folder. Open its run.json and read the terminal error. The folder preserves the output from completed steps. Fix the reported setup or connection issue before starting a new run.

## macOS and Linux

Use Python 3.12 and run these commands from the repository folder:

~~~bash
python3.12 --version
python3.12 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
nano .env
~~~

Fill in PURDUE_API_KEY and SEC_USER_AGENT as described above. Then start the browser app:

~~~bash
.venv/bin/python desk_ui.py
~~~

Open http://127.0.0.1:8765/ if it does not open automatically. Keep the terminal open and press Ctrl+C to stop the server. For a command-line ticker run, use:

~~~bash
.venv/bin/python one_desk.py MSFT
~~~

## Other project commands

These commands are not needed to start the browser app.

The command examples below use the Windows virtual-environment path. On macOS or Linux, replace .\.venv\Scripts\python.exe with .venv/bin/python.

### Run one SEC data step

The data desk needs SEC_USER_AGENT in .env. Replace 1 with a step number from the table:

~~~powershell
.\.venv\Scripts\python.exe equity_research_data_desk.py MSFT --step 1
~~~

| Step | Action |
| --- | --- |
| 1 | Resolve a ticker to a company and CIK |
| 2 | Select recent filings |
| 3 | Download filings and convert them to text |
| 4 | Select annual XBRL facts |
| 5 | Calculate ratios and free cash flow |
| 6 | Find quarterly revenue and diluted EPS in the earnings release |
| 7 | Retrieve peer facts; provide peers with --peers AAPL GOOGL |

### Run the separate source-text research agent

This script reads source text from a JSON file. It does not fetch sources. Follow [the research agent guide](docs/RESEARCH_ANALYST.md), set OPENAI_API_KEY in .env, and run:

~~~powershell
.\.venv\Scripts\python.exe research_analyst.py sources.json --output research_brief.json
~~~

### Run the older team-only workflow

The integrated browser and one_desk.py command are the recommended way to run the full joined desk. The older desk_flow.py command runs a team-only workflow:

~~~powershell
.\.venv\Scripts\python.exe desk_flow.py MSFT --peers AAPL GOOGL --price 400
~~~

Replace the ticker, peer tickers, and price. The supplied price is an unverified user input. See [the flow guide](docs/DESK_FLOW.md) for the workflow and its limitations.

### Spinoff seeker and worksheet guides

The joined desk's screen option is described above. For the separate seeker and worksheet procedures, use the included [spinoff seeker guide](.agents/skills/us-spinoff-seeker/SKILL.md), [worksheet guide](.agents/skills/us-spinoff-worksheet/SKILL.md), and [worksheet rules](docs/lab07_worksheet_rules.md). These optional workflows can need LSEG Workspace access and a separate LSEG library setup. They are not needed for a standard ticker run.

## Run the offline test suite

From the repository folder, run:

~~~powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
~~~

These tests do not run a live research desk. A passing test suite does not confirm that your API key, SEC connection, model access, or live report generation works.

## Project files

| Path | Purpose |
| --- | --- |
| desk_ui.py and desk_ui/ | Local browser app |
| one_desk.py | Joined desk command, run folders, replay, and checks |
| desk_flow.py | Team-only equity research workflow |
| equity_research_data_desk.py | SEC data collection |
| research_analyst.py | Separate research agent for supplied source text |
| equity_desk/ | Supporting Python modules |
| .agents/skills/us-spinoff-seeker/ | Included spinoff screening workflow |
| .agents/skills/us-spinoff-worksheet/ | Included worksheet workflow |
| tests/ | Offline unit tests |
| docs/ | Workflow guides, worksheet rules, and reference material |

The spinoff seeker is a screen, not an investment recommendation. It can miss filings or facts because its extractors support limited filing formats. Worksheet outputs can contain missing facts or unresolved evidence gaps. Review original SEC filings and all report sources independently.
