#!/usr/bin/env python3
"""
Social Media Analysis Database - Web Application
CS 5330/7330 Spring 2026 - Group 12
David Storey, Ramchandar Rao Swargam, Wyatt Singleton

A Flask web application for managing a social media analysis database.
Supports data entry, post queries, experiment queries, and the 7330
query-then-list-experiments feature.

Usage:
    pip install flask mysql-connector-python
    python app.py
    Then open http://localhost:5000 in your browser.
"""

import os
import mysql.connector
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = 'social_media_analysis_secret_key_2026'

# ---------------------------------------------------------------------------
# Database connection
# ---------------------------------------------------------------------------

def read_config(path='config.txt'):
    """Read DB credentials from config.txt (key=value, one per line)."""
    cfg = {}
    config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), path)
    with open(config_path) as f:
        for line in f:
            line = line.strip()
            if line and '=' in line and not line.startswith('#'):
                k, v = line.split('=', 1)
                cfg[k.strip()] = v.strip()
    return cfg


def get_db():
    """Return a fresh MySQL connection using config.txt credentials."""
    cfg = read_config()
    return mysql.connector.connect(
        host=cfg.get('host', 'localhost'),
        user=cfg['user'],
        password=cfg['password'],
        database=cfg['database']
    )


def init_db():
    """Run schema.sql to create all tables (safe to re-run)."""
    cfg = read_config()
    conn = mysql.connector.connect(
        host=cfg.get('host', 'localhost'),
        user=cfg['user'],
        password=cfg['password']
    )
    cur = conn.cursor()
    db_name = cfg['database']
    cur.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")
    conn.commit()
    cur.close()
    conn.close()

    conn = get_db()
    cur = conn.cursor()
    schema_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'schema.sql')
    with open(schema_path) as f:
        sql = f.read()
    for stmt in sql.split(';'):
        stmt = stmt.strip()
        if stmt:
            cur.execute(stmt)
    conn.commit()
    cur.close()
    conn.close()


# ---------------------------------------------------------------------------
# Error handlers
# ---------------------------------------------------------------------------

@app.errorhandler(500)
def internal_error(e):
    return render_template('index.html'), 500

@app.errorhandler(404)
def not_found(e):
    return redirect(url_for('index'))


# ---------------------------------------------------------------------------
# Routes - Home
# ---------------------------------------------------------------------------

@app.route('/')
def index():
    return render_template('index.html')


# ---------------------------------------------------------------------------
# Routes - Data Entry
# ---------------------------------------------------------------------------

@app.route('/add_project', methods=['GET', 'POST'])
def add_project():
    if request.method == 'POST':
        pname = request.form['project_name'].strip()
        mfirst = request.form['manager_first_name'].strip()
        mlast = request.form['manager_last_name'].strip()
        inst = request.form['institute_name'].strip()
        sdate = request.form['start_date']
        edate = request.form['end_date']
        if not all([pname, mfirst, mlast, inst, sdate, edate]):
            flash('All fields are required.', 'danger')
            return redirect(url_for('add_project'))
        if edate < sdate:
            flash('End date must be on or after start date.', 'danger')
            return redirect(url_for('add_project'))
        conn = get_db()
        cur = conn.cursor()
        try:
            # Auto-create institute if it doesn't exist
            cur.execute("INSERT IGNORE INTO Institute (institute_name) VALUES (%s)", (inst,))
            cur.execute(
                "INSERT INTO Project (project_name, manager_first_name, manager_last_name, "
                "institute_name, start_date, end_date) VALUES (%s,%s,%s,%s,%s,%s)",
                (pname, mfirst, mlast, inst, sdate, edate)
            )
            conn.commit()
            flash(f'Project "{pname}" created successfully.', 'success')
        except mysql.connector.IntegrityError:
            conn.rollback()
            flash('A project with that name already exists.', 'danger')
        except mysql.connector.Error:
            conn.rollback()
            flash('A database error occurred. Please check your input and try again.', 'danger')
        finally:
            cur.close(); conn.close()
        return redirect(url_for('add_project'))
    return render_template('add_project.html')


@app.route('/add_post', methods=['GET', 'POST'])
def add_post():
    if request.method == 'POST':
        media = request.form['media_name'].strip()
        username = request.form['username'].strip()
        post_text = request.form['post_text'].strip()
        post_time = request.form['post_time'].strip()
        city = request.form.get('city', '').strip() or None
        state = request.form.get('state', '').strip() or None
        country = request.form.get('country', '').strip() or None
        likes = request.form.get('num_likes', '').strip()
        dislikes = request.form.get('num_dislikes', '').strip()
        has_mm = request.form.get('has_multimedia') == '1'
        repost_of = request.form.get('repost_of', '').strip() or None

        # Optional user profile fields
        first_name = request.form.get('first_name', '').strip() or None
        last_name = request.form.get('last_name', '').strip() or None
        cob = request.form.get('country_of_birth', '').strip() or None
        cor = request.form.get('country_of_residence', '').strip() or None
        age = request.form.get('age', '').strip() or None
        gender = request.form.get('gender', '').strip() or None
        verified = request.form.get('is_verified', '')

        if not all([media, username, post_text, post_time]):
            flash('Media, username, post text, and time are required.', 'danger')
            return redirect(url_for('add_post'))

        try:
            likes = int(likes) if likes else None
            dislikes = int(dislikes) if dislikes else None
            age = int(age) if age else None
            repost_of = int(repost_of) if repost_of else None
        except ValueError:
            flash('Likes, dislikes, age, and repost ID must be numbers.', 'danger')
            return redirect(url_for('add_post'))

        if likes is not None and likes < 0:
            flash('Likes cannot be negative.', 'danger')
            return redirect(url_for('add_post'))
        if dislikes is not None and dislikes < 0:
            flash('Dislikes cannot be negative.', 'danger')
            return redirect(url_for('add_post'))
        if age is not None and age < 0:
            flash('Age cannot be negative.', 'danger')
            return redirect(url_for('add_post'))
        is_verified = None
        if verified == '1':
            is_verified = True
        elif verified == '0':
            is_verified = False

        conn = get_db()
        cur = conn.cursor()
        try:
            # Ensure the social media platform exists
            cur.execute("INSERT IGNORE INTO SocialMedia (media_name) VALUES (%s)", (media,))

            # Get or create the user account
            cur.execute(
                "SELECT account_id FROM UserAccount WHERE media_name=%s AND username=%s",
                (media, username)
            )
            row = cur.fetchone()
            if row:
                acct_id = row[0]
                # Update user profile if new info provided
                updates = []
                vals = []
                for col, val in [('first_name', first_name), ('last_name', last_name),
                                 ('country_of_birth', cob), ('country_of_residence', cor),
                                 ('age', age), ('gender', gender), ('is_verified', is_verified)]:
                    if val is not None:
                        updates.append(f"{col}=%s")
                        vals.append(val)
                if updates:
                    vals.append(acct_id)
                    cur.execute(f"UPDATE UserAccount SET {', '.join(updates)} WHERE account_id=%s", vals)
            else:
                cur.execute(
                    "INSERT INTO UserAccount (media_name, username, first_name, last_name, "
                    "country_of_birth, country_of_residence, age, gender, is_verified) "
                    "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                    (media, username, first_name, last_name, cob, cor, age, gender, is_verified)
                )
                acct_id = cur.lastrowid

            # Insert the post (duplicate time for same account triggers UNIQUE error)
            cur.execute(
                "INSERT INTO Post (account_id, post_text, post_time, city, state, country, "
                "num_likes, num_dislikes, has_multimedia, repost_of) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                (acct_id, post_text, post_time, city, state, country,
                 likes, dislikes, has_mm, repost_of)
            )
            conn.commit()
            flash('Post added successfully.', 'success')
        except mysql.connector.IntegrityError:
            conn.rollback()
            flash('Could not add post. Check for duplicate post time or invalid repost ID.', 'danger')
        except mysql.connector.Error:
            conn.rollback()
            flash('A database error occurred. Please check your input and try again.', 'danger')
        finally:
            cur.close(); conn.close()
        return redirect(url_for('add_post'))

    # GET: fetch existing projects for the association dropdown
    return render_template('add_post.html')


@app.route('/add_post_to_project', methods=['GET', 'POST'])
def add_post_to_project():
    """Associate existing posts with a project and enter analysis results."""
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT project_name FROM Project ORDER BY project_name")
    projects = cur.fetchall()
    # Fetch recent posts so the user can see available post IDs
    cur.execute("""
        SELECT p.post_id, p.post_text, p.post_time, ua.media_name, ua.username
        FROM Post p JOIN UserAccount ua ON p.account_id = ua.account_id
        ORDER BY p.post_id DESC LIMIT 50
    """)
    recent_posts = cur.fetchall()
    cur.close(); conn.close()

    if request.method == 'POST':
        project = request.form['project_name']
        post_id = request.form['post_id'].strip()
        field_name = request.form['field_name'].strip()
        field_value = request.form['field_value'].strip()

        if not all([project, post_id, field_name, field_value]):
            flash('All fields are required.', 'danger')
            return redirect(url_for('add_post_to_project'))

        try:
            post_id_int = int(post_id)
        except ValueError:
            flash('Post ID must be a number.', 'danger')
            return redirect(url_for('add_post_to_project'))

        conn = get_db()
        cur = conn.cursor()
        try:
            # Verify the post exists before inserting
            cur.execute("SELECT post_id FROM Post WHERE post_id=%s", (post_id_int,))
            if not cur.fetchone():
                flash(f'Post ID {post_id_int} does not exist.', 'danger')
                cur.close(); conn.close()
                return redirect(url_for('add_post_to_project'))

            cur.execute(
                "INSERT INTO AnalysisResult (project_name, post_id, field_name, field_value) "
                "VALUES (%s,%s,%s,%s) "
                "ON DUPLICATE KEY UPDATE field_value=%s",
                (project, post_id_int, field_name, field_value, field_value)
            )
            conn.commit()
            flash(f'Analysis result saved for post {post_id_int}.', 'success')
        except mysql.connector.IntegrityError:
            conn.rollback()
            flash('Could not save result. Check that the project and post ID are valid.', 'danger')
        except mysql.connector.Error:
            conn.rollback()
            flash('A database error occurred. Please check your input and try again.', 'danger')
        finally:
            cur.close(); conn.close()
        return redirect(url_for('add_post_to_project'))

    return render_template('add_post_to_project.html', projects=projects, recent_posts=recent_posts)


@app.route('/link_accounts', methods=['GET', 'POST'])
def link_accounts():
    """Link multiple user accounts to the same person."""
    if request.method == 'POST':
        account_ids = request.form.getlist('account_ids')
        person_first = request.form.get('person_first', '').strip() or None
        person_last = request.form.get('person_last', '').strip() or None

        if len(account_ids) < 2:
            flash('Select at least 2 accounts to link.', 'danger')
            return redirect(url_for('link_accounts'))

        conn = get_db()
        cur = conn.cursor()
        try:
            # Check if any selected account already has a person_id
            fmt = ','.join(['%s'] * len(account_ids))
            cur.execute(
                f"SELECT person_id FROM UserAccount WHERE account_id IN ({fmt}) "
                f"AND person_id IS NOT NULL LIMIT 1",
                account_ids
            )
            row = cur.fetchone()
            if row:
                pid = row[0]
                # Update the person's name if provided
                if person_first or person_last:
                    updates = []
                    vals = []
                    if person_first:
                        updates.append("first_name=%s"); vals.append(person_first)
                    if person_last:
                        updates.append("last_name=%s"); vals.append(person_last)
                    vals.append(pid)
                    cur.execute(f"UPDATE Person SET {', '.join(updates)} WHERE person_id=%s", vals)
            else:
                cur.execute(
                    "INSERT INTO Person (first_name, last_name) VALUES (%s, %s)",
                    (person_first, person_last)
                )
                pid = cur.lastrowid

            cur.execute(
                f"UPDATE UserAccount SET person_id=%s WHERE account_id IN ({fmt})",
                [pid] + account_ids
            )
            conn.commit()
            flash(f'Linked {len(account_ids)} accounts to Person #{pid}.', 'success')
        except mysql.connector.Error:
            conn.rollback()
            flash('A database error occurred while linking accounts.', 'danger')
        finally:
            cur.close(); conn.close()
        return redirect(url_for('link_accounts'))

    # GET: list all accounts
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute(
        "SELECT account_id, media_name, username, first_name, last_name, person_id "
        "FROM UserAccount ORDER BY media_name, username"
    )
    accounts = cur.fetchall()
    cur.close(); conn.close()
    return render_template('link_accounts.html', accounts=accounts)


# ---------------------------------------------------------------------------
# Routes - Query Posts
# ---------------------------------------------------------------------------

@app.route('/query_posts', methods=['GET', 'POST'])
def query_posts():
    posts = None
    if request.method == 'POST':
        media = request.form.get('media_name', '').strip()
        start_time = request.form.get('start_time', '').strip()
        end_time = request.form.get('end_time', '').strip()
        username = request.form.get('username', '').strip()
        q_media = request.form.get('q_media', '').strip()  # media for username filter
        first_name = request.form.get('first_name', '').strip()
        last_name = request.form.get('last_name', '').strip()

        where = []
        params = []

        # Use q_media (username-specific platform) if provided, else use media
        effective_media = q_media if (username and q_media) else media
        if effective_media:
            where.append("ua.media_name = %s")
            params.append(effective_media)
        if start_time:
            where.append("p.post_time >= %s")
            params.append(start_time)
        if end_time:
            where.append("p.post_time <= %s")
            params.append(end_time)
        if username:
            where.append("ua.username = %s")
            params.append(username)
        if first_name:
            where.append("ua.first_name = %s")
            params.append(first_name)
        if last_name:
            where.append("ua.last_name = %s")
            params.append(last_name)

        where_clause = " AND ".join(where) if where else "1=1"

        conn = get_db()
        cur = conn.cursor(dictionary=True)
        cur.execute(f"""
            SELECT p.post_id, p.post_text, p.post_time,
                   ua.media_name, ua.username,
                   ua.first_name AS user_first, ua.last_name AS user_last
            FROM Post p
            JOIN UserAccount ua ON p.account_id = ua.account_id
            WHERE {where_clause}
            ORDER BY p.post_time DESC
            LIMIT 500
        """, params)
        posts = cur.fetchall()

        # For each post, fetch associated projects
        for post in posts:
            cur.execute(
                "SELECT DISTINCT project_name FROM AnalysisResult WHERE post_id=%s",
                (post['post_id'],)
            )
            post['projects'] = [r['project_name'] for r in cur.fetchall()]

        cur.close(); conn.close()

    return render_template('query_posts.html', posts=posts)


# ---------------------------------------------------------------------------
# Routes - Query Experiment
# ---------------------------------------------------------------------------

@app.route('/query_experiment', methods=['GET', 'POST'])
def query_experiment():
    project = None
    posts = None
    field_stats = None

    if request.method == 'POST':
        project = request.form['project_name'].strip()
        if not project:
            flash('Enter a project name.', 'danger')
            return redirect(url_for('query_experiment'))

        conn = get_db()
        cur = conn.cursor(dictionary=True)

        # Check project exists
        cur.execute("SELECT * FROM Project WHERE project_name=%s", (project,))
        proj_row = cur.fetchone()
        if not proj_row:
            flash(f'Project "{project}" not found.', 'warning')
            cur.close(); conn.close()
            return render_template('query_experiment.html',
                                   project=None, posts=None, field_stats=None)

        # Get all posts associated with this project
        cur.execute("""
            SELECT DISTINCT p.post_id, p.post_text, p.post_time,
                   ua.media_name, ua.username
            FROM AnalysisResult ar
            JOIN Post p ON ar.post_id = p.post_id
            JOIN UserAccount ua ON p.account_id = ua.account_id
            WHERE ar.project_name = %s
            ORDER BY p.post_time DESC
        """, (project,))
        posts = cur.fetchall()
        total_posts = len(posts)

        # For each post, get the analysis results
        for post in posts:
            cur.execute(
                "SELECT field_name, field_value FROM AnalysisResult "
                "WHERE project_name=%s AND post_id=%s",
                (project, post['post_id'])
            )
            post['results'] = cur.fetchall()

        # Field completion stats: for each field, % of posts that have a value
        if total_posts > 0:
            cur.execute("""
                SELECT field_name, COUNT(DISTINCT post_id) AS cnt
                FROM AnalysisResult
                WHERE project_name = %s
                GROUP BY field_name
            """, (project,))
            field_stats = []
            for r in cur.fetchall():
                pct = round(r['cnt'] / total_posts * 100, 1)
                field_stats.append({
                    'field_name': r['field_name'],
                    'count': r['cnt'],
                    'total': total_posts,
                    'pct': pct
                })

        cur.close(); conn.close()

    return render_template('query_experiment.html',
                           project=project, posts=posts, field_stats=field_stats)


# ---------------------------------------------------------------------------
# Routes - 7330: Query Posts → List Associated Experiments
# ---------------------------------------------------------------------------

@app.route('/query_posts_experiments', methods=['GET', 'POST'])
def query_posts_experiments():
    """7330 feature: query posts, then list all experiments for those posts."""
    posts = None
    experiments = None

    if request.method == 'POST':
        media = request.form.get('media_name', '').strip()
        start_time = request.form.get('start_time', '').strip()
        end_time = request.form.get('end_time', '').strip()
        username = request.form.get('username', '').strip()
        q_media = request.form.get('q_media', '').strip()
        first_name = request.form.get('first_name', '').strip()
        last_name = request.form.get('last_name', '').strip()

        where = []
        params = []
        effective_media = q_media if (username and q_media) else media
        if effective_media:
            where.append("ua.media_name = %s"); params.append(effective_media)
        if start_time:
            where.append("p.post_time >= %s"); params.append(start_time)
        if end_time:
            where.append("p.post_time <= %s"); params.append(end_time)
        if username:
            where.append("ua.username = %s"); params.append(username)
        if first_name:
            where.append("ua.first_name = %s"); params.append(first_name)
        if last_name:
            where.append("ua.last_name = %s"); params.append(last_name)

        where_clause = " AND ".join(where) if where else "1=1"

        conn = get_db()
        cur = conn.cursor(dictionary=True)

        # Step 1: find posts matching the query
        cur.execute(f"""
            SELECT p.post_id, p.post_text, p.post_time,
                   ua.media_name, ua.username
            FROM Post p
            JOIN UserAccount ua ON p.account_id = ua.account_id
            WHERE {where_clause}
            ORDER BY p.post_time DESC
            LIMIT 500
        """, params)
        posts = cur.fetchall()

        if posts:
            post_ids = [p['post_id'] for p in posts]
            fmt = ','.join(['%s'] * len(post_ids))

            # Step 2: find all experiments that analysed any of those posts
            cur.execute(f"""
                SELECT DISTINCT project_name FROM AnalysisResult
                WHERE post_id IN ({fmt})
            """, post_ids)
            exp_names = [r['project_name'] for r in cur.fetchall()]

            experiments = []
            for ename in exp_names:
                # Get project info
                cur.execute("SELECT * FROM Project WHERE project_name=%s", (ename,))
                proj = cur.fetchone()

                # Get posts from this experiment that overlap with queried posts
                cur.execute(f"""
                    SELECT DISTINCT p.post_id, p.post_text, p.post_time,
                           ua.media_name, ua.username
                    FROM AnalysisResult ar
                    JOIN Post p ON ar.post_id = p.post_id
                    JOIN UserAccount ua ON p.account_id = ua.account_id
                    WHERE ar.project_name = %s AND ar.post_id IN ({fmt})
                    ORDER BY p.post_time DESC
                """, [ename] + post_ids)
                exp_posts = cur.fetchall()
                total_exp_posts = len(exp_posts)

                for ep in exp_posts:
                    cur.execute(
                        "SELECT field_name, field_value FROM AnalysisResult "
                        "WHERE project_name=%s AND post_id=%s",
                        (ename, ep['post_id'])
                    )
                    ep['results'] = cur.fetchall()

                # Field stats
                field_stats = []
                if total_exp_posts > 0:
                    cur.execute(f"""
                        SELECT field_name, COUNT(DISTINCT post_id) AS cnt
                        FROM AnalysisResult
                        WHERE project_name = %s AND post_id IN ({fmt})
                        GROUP BY field_name
                    """, [ename] + post_ids)
                    for r in cur.fetchall():
                        pct = round(r['cnt'] / total_exp_posts * 100, 1)
                        field_stats.append({
                            'field_name': r['field_name'],
                            'count': r['cnt'],
                            'total': total_exp_posts,
                            'pct': pct
                        })

                experiments.append({
                    'project': proj,
                    'posts': exp_posts,
                    'field_stats': field_stats
                })

        cur.close(); conn.close()

    return render_template('query_posts_experiments.html',
                           posts=posts, experiments=experiments)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

if __name__ == '__main__':
    # Auto-create database and tables on first run (safe to re-run)
    try:
        init_db()
    except Exception as e:
        print(f"Warning: Could not initialize database: {e}")
        print("Make sure MySQL is running and config.txt has the correct credentials.")
    print("Social Media Analysis Database")
    print("Open http://localhost:5000 in your browser.")
    app.run(debug=False, port=5000)
