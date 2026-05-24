# Social Media Analysis Database

A full-stack web application backed by a normalized MySQL database for storing social media posts across multiple platforms and analyzing them under research projects.

**Course:** SMU CS 5330/7330 — Database Concepts (Spring 2026)
**Team:** David Storey, Ramchandar Rao Swargam, Wyatt Singleton

---

## What it does

- Stores social media posts from multiple platforms (Facebook, Instagram, etc.) along with user account profiles, real-world person identities, and post metadata (location, likes, reposts).
- Lets research institutes run projects that analyze posts and record per-field results (e.g. `sentiment = positive`, `political_leaning = neutral`) with partial-result support.
- Offers a browser UI for data entry (add posts, projects, analysis results, link accounts to people) and querying (search posts by platform / time / username, drill down to which projects analyzed each post).

## Stack

- **Backend:** Python 3, Flask
- **Database:** MySQL 8 (7 normalized tables, foreign keys, CHECK constraints, composite primary keys)
- **Driver:** `mysql-connector-python`
- **Frontend:** Jinja2 templates (HTML + CSS)

## Schema highlights

The schema demonstrates several non-trivial relational modeling patterns:

- **`AnalysisResult`** — ternary many-to-many relationship with composite primary key `(project_name, post_id, field_name)` allowing partial results across projects/posts/fields.
- **`Post.repost_of`** — self-referencing foreign key with `ON DELETE SET NULL`, modeling reposts without orphaning derived posts when an original is deleted.
- **`UserAccount`** — `UNIQUE (media_name, username)` enforces per-platform username uniqueness without preventing the same handle existing on different platforms.
- **`Person ↔ UserAccount`** — optional 1:N with `ON DELETE SET NULL`, supporting the real-world case where you may not know which accounts belong to the same person.
- **`Project.end_date >= start_date`** — enforced via CHECK constraint.

See [`schema.sql`](schema.sql) for the full DDL and [`Final_Report.docx`](Final_Report.docx) for the design rationale.

## Project structure

```
.
├── app.py              # Flask application (routes, query handlers)
├── setup.py            # One-time DB + table creation
├── schema.sql          # CREATE TABLE statements for all 7 tables
├── config.txt          # DB connection settings (edit before first run)
├── requirements.txt    # Python dependencies
├── templates/          # Jinja2 HTML templates
└── Final_Report.docx   # Full design report with ER diagram
```

## Getting started

### Prerequisites

- MySQL Server 8.0+
- Python 3.8+
- pip

### Setup

1. Clone the repo:
   ```bash
   git clone https://github.com/<your-username>/social-media-analysis-db.git
   cd social-media-analysis-db
   ```

2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Edit `config.txt` with your MySQL credentials:
   ```
   host=localhost
   user=root
   password=<your-password-or-blank>
   database=social_media_analysis
   ```

4. Create the database and tables:
   ```bash
   python setup.py
   ```

5. Run the app:
   ```bash
   python app.py
   ```

6. Open [http://localhost:5000](http://localhost:5000) in your browser.

## Features

**Data Entry**
- Add a research project (auto-creates the institute if new)
- Add a post (auto-creates the platform and user account if new)
- Record analysis results one field at a time
- Link multiple accounts to a single real-world person

**Queries**
- Search posts by platform, time range, username, or poster name (filters combine with AND)
- View all posts analyzed by a given project, with a field-completion percentage table
- Posts → Experiments: search posts, then auto-list every project that analyzed any matching post

## My contribution

Worked across both Python and SQL layers — contributed to schema design (composite PKs, CASCADE/SET NULL choices), Flask query handlers, and SQL queries joining posts/accounts/projects.

## Notes

Class project, not production. Built for the CS 5330/7330 final assignment, Spring 2026.
