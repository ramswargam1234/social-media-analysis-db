#!/usr/bin/env python3
"""
Setup script: creates the database and all tables from schema.sql.
Run this once before starting app.py.

Usage:
    1. Edit config.txt with your MySQL credentials
    2. python setup.py
"""

import os
import sys

try:
    import mysql.connector
except ImportError:
    print("mysql-connector-python is not installed.")
    print("Run:  pip install mysql-connector-python")
    sys.exit(1)


def read_config(path='config.txt'):
    cfg = {}
    config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), path)
    with open(config_path) as f:
        for line in f:
            line = line.strip()
            if line and '=' in line and not line.startswith('#'):
                k, v = line.split('=', 1)
                cfg[k.strip()] = v.strip()
    return cfg


def main():
    cfg = read_config()
    db_name = cfg['database']

    print(f"Connecting to MySQL as {cfg['user']}@{cfg.get('host', 'localhost')} ...")
    conn = mysql.connector.connect(
        host=cfg.get('host', 'localhost'),
        user=cfg['user'],
        password=cfg['password']
    )
    cur = conn.cursor()
    print(f"Creating database '{db_name}' if it does not exist ...")
    cur.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")
    conn.commit()
    cur.close()
    conn.close()

    print("Running schema.sql ...")
    conn = mysql.connector.connect(
        host=cfg.get('host', 'localhost'),
        user=cfg['user'],
        password=cfg['password'],
        database=db_name
    )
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
    print("Done! All tables created successfully.")
    print(f"You can now run:  python app.py")


if __name__ == '__main__':
    main()
