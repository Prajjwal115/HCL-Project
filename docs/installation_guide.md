# Installation & System-Matched Software Guide

## 1. Detected Workstation Profile
- **OS:** Windows 11 (64-bit, Build 26300)
- **RAM:** 16 GB (`15.43 GB` usable)
- **CPU:** 18 logical processors
- **Storage:** 951.6 GB SSD (`~730 GB` free)
- **Pre-installed & Ready:** WSL 2 (`Ubuntu-24.04` with Python `3.12.3`), Git `2.51.0`, Node.js `v24.14.0`, Microsoft PowerPoint (Office 16), `uv 0.10.8`.

## 2. Recommended Software Selection (Optimized for 16 GB RAM & Windows 11)

| Software | Purpose | Status / Recommendation | Download Source |
| :--- | :--- | :--- | :--- |
| **Python 3.12 (Official PSF or WSL Ubuntu)** | Run `src/main.py` & `notebooks/movie_analysis.ipynb` | **Ready in WSL**; for native Windows, install official **PSF signed Python 3.12** (avoids Smart App Control DLL blocks on unsigned `uv` Python binaries) | [python.org/downloads](https://www.python.org/downloads/windows/) or `winget install Python.Python.3.12` |
| **Oracle Database 23ai Free (or 21c XE) + SQL Developer / SQLcl** | Execute `sql/*.sql` locally | **Recommended for 16 GB RAM:** Oracle 23ai Free Container/Windows or **Oracle Live SQL** (zero-install cloud fallback if you want to save RAM) + **SQL Developer** | [oracle.com/database/free](https://www.oracle.com/database/technologies/free-downloads.html) & [SQL Developer](https://www.oracle.com/database/sqldeveloper/technologies/download/) |
| **Microsoft Power BI Desktop (64-bit)** | Open/build `.pbix` from `powerbi/*.md` & `cinematic_theme.json` | **Install Required** (Free on Windows; uses ~1–2 GB RAM comfortably on your 16 GB system) | Microsoft Store (`Power BI Desktop`) or `winget install Microsoft.PowerBI` |
| **GitHub CLI (`gh`)** | Create repo, push & enable GitHub Pages from terminal | **Recommended** (`< 30 MB`) | `winget install GitHub.cli` or [cli.github.com](https://cli.github.com/) |

## 3. Quick Setup Commands

```powershell
# 1. Install GitHub CLI, Power BI Desktop, and signed Python 3.12 (run in Windows PowerShell)
winget install GitHub.cli
winget install Microsoft.PowerBI
winget install Python.Python.3.12

# 2. Authenticate GitHub CLI
gh auth login

# 3. Install Python dependencies and run the pipeline
pip install -r requirements.txt
python src/main.py
```
