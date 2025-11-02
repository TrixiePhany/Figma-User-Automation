# Figma User Automation
A lightweight agentic automation prototype for provisioning and de-provisioning Figma users through the web UI when SCIM or Admin APIs are unavailable.

## My Architecture
- **Intent Layer** – interprets UI and finds elements dynamically.
- **Execution Layer** – uses Playwright to click, type, and navigate.
- **Validation Layer** – confirms success with screenshots and logs.

## Setup
1. Clone or download this repo.
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate    # or venv\Scripts\activate on Windows

## Install dependencies:
   ```bash
   pip install playwright pyyaml python-dotenv
   playwright install
   
##
##
##