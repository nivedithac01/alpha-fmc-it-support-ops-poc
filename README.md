# Alpha FMC IT Asset & Onboarding Manager

A Python CLI tool demonstrating IT support operations automation for a financial services consulting environment — covering employee onboarding, IT asset inventory management, and offboarding workflows.

## Overview

This POC mirrors the day-to-day operational responsibilities of a Junior IT Support Engineer at Alpha FMC:
- Automating the laptop provisioning and account setup checklist for new consultant joiners
- Tracking hardware assets (device assignments, warranty status, peripheral allocation)
- Managing the offboarding workflow (account deactivation steps, device recovery)

## Features

### 1. Employee Onboarding Checklist (`onboarding`)
- Generates a structured IT onboarding checklist for a new employee
- Covers: Windows laptop setup, Azure AD account creation, Office 365 licence assignment, Slack/Zoom/Jira access, VPN configuration, peripheral allocation, AV briefing
- Outputs a timestamped checklist report

### 2. Asset Inventory Management (`inventory`)
- Add, list, and update IT assets (laptops, mobiles, monitors, peripherals, docking stations)
- Track device assignments to employees
- Monitor warranty expiry dates
- Generate asset utilisation summary

### 3. Offboarding Workflow (`offboarding`)
- Step-by-step IT offboarding checklist
- Account deactivation steps (Azure AD, Office 365, Slack, VPN)
- Device recovery and re-imaging instructions
- Generates a completion report

### 4. SLA & Ticket Tracker (`tickets`)
- Log and manage support tickets
- Priority-based SLA thresholds (P1/P2/P3)
- Report on open/resolved tickets and SLA compliance

## Usage

```bash
# Install dependencies
pip install -r requirements.txt

# Run onboarding checklist for a new joiner
python asset_manager.py onboarding --name "Jane Smith" --role "Consultant" --start-date "2026-04-01"

# Add an asset to inventory
python asset_manager.py inventory add --type laptop --model "Dell Latitude 5540" --serial "ABC12345" --assignee "Jane Smith"

# List all assets
python asset_manager.py inventory list

# Run offboarding for a leaver
python asset_manager.py offboarding --name "John Doe" --last-day "2026-03-31"

# View open tickets
python asset_manager.py tickets list --status open
```

## Project Structure

```
alpha-fmc-it-support-ops-poc/
├── asset_manager.py     # Main CLI application
├── requirements.txt     # Python dependencies
├── .gitignore
└── README.md
```

## Relevance to Alpha FMC Junior IT Support Engineer Role

| POC Feature | Alpha FMC JD Requirement |
|---|---|
| Onboarding checklist automation | "Assisting employee onboarding and offboarding" |
| Azure AD / O365 provisioning steps | "Office 365, Active Directory, and Azure proficiency" |
| Asset inventory tracking | "Supporting laptops, mobiles, printers, and peripherals" |
| SLA ticket management | "Managing support requests through ticketing systems (Halo)" |
| Offboarding workflow | "Ensuring compliance with IT policies and procedures" |
| Python CLI automation | Scripting & process automation skills |

## Tech Stack

- **Python 3.9+** — core application
- **Rich** — terminal output formatting
- **Click** — CLI framework
- **JSON** — lightweight data persistence

## Author

Niveditha Cherukuri | [LinkedIn](https://www.linkedin.com/in/niveditha-cherukuri-8440033b5) | [GitHub](https://github.com/nivedithac01)
