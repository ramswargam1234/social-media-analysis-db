Social Media Analysis Database - Group 12
CS 5330/7330 Spring 2026
David Storey, Ramchandar Rao Swargam, Wyatt Singleton

==========================================
WHAT'S IN THIS FOLDER
==========================================

app.py              - The main application. This is what you run.
schema.sql          - The database tables (7 tables). You don't need to run this manually.
setup.py            - Creates the database for you. Run this once before app.py.
config.txt          - Database login settings. Edit if your MySQL password is different.
requirements.txt    - Python packages needed (flask, mysql-connector-python).
Final_Report.docx   - The written report for submission.
templates/          - HTML pages for the web interface (don't edit these).

==========================================
HOW TO SET UP (one time only)
==========================================

1. Install MySQL if you don't have it:
   - Mac:    brew install mysql && brew services start mysql
   - Windows: Download from https://dev.mysql.com/downloads/installer/

2. Install Python packages:
   pip install flask mysql-connector-python

3. Edit config.txt if needed:
   - If your MySQL has a password, type it after "password="
   - If no password, leave it blank (password=)

4. Create the database:
   python3 setup.py

==========================================
HOW TO RUN
==========================================

1. Make sure MySQL is running
2. Open Terminal, go to this folder:
   cd ~/Desktop/Group12
3. Run:
   python3 app.py
4. Open your browser to:
   http://localhost:5000

That's it! The app will open in your browser.

==========================================
QUICK GUIDE TO THE APP
==========================================

Data Entry:
  - Add Project: Create a research project (name, dates, institute, manager)
  - Add Post: Enter a social media post (platform, username, text)
  - Enter Analysis Results: Link a post to a project with a result (e.g. sentiment=positive)
  - Link Accounts: Connect multiple accounts that belong to the same person

Queries:
  - Query Posts: Search posts by platform, time, username, or poster name
  - Query Experiment: Look up a project to see its posts and field completion %
  - Posts -> Experiments (7330): Search posts, then see which experiments analyzed them
