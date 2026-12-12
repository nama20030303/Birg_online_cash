"""Explicit PostgreSQL migrator. Not run at application startup.

Back up and test restore before use. Never apply to an operational database
without independent review; migration baseline checks names, not semantics.
"""
import argparse
import hashlib
import os
import re
from pathlib import Path
from sqlalchemy import create_engine
from app.config import get_settings
from app.database import Base
import app.models  # noqa: register models

BASELINE_TABLES = {
    'users', 'user_sessions', 'user_profiles', 'task_providers', 'tasks',
    'task_completions', 'provider_postbacks', 'wallets', 'transactions',
    'withdrawals', 'referrals', 'referral_rewards', 'notifications',
    'support_tickets', 'support_messages', 'admin_users', 'admin_logs',
    'system_settings', 'exchange_rates',
}

class MigrationError(Exception): pass

def find_migrations(directory):
    paths = sorted(Path(directory).glob('[0-9][0-9][0-9]_*.sql'))
    versions = [int(path.name[:3]) for path in paths]
    if not paths or versions != list(range(1, len(paths)+1)):
        raise MigrationError('Migration files must be present, unique and sequential from 001')
    return paths

def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def transaction_body(path):
    sql=path.read_text(encoding='utf-8')
    # Scripts may include a single top-level BEGIN/COMMIT; the runner owns
    # transaction boundaries so a failed migration cannot be recorded as applied.
    begins=list(re.finditer(r'^BEGIN;\s*$', sql, flags=re.MULTILINE))
    commits=list(re.finditer(r'^COMMIT;\s*$', sql, flags=re.MULTILINE))
    if len(begins) != len(commits) or len(begins)>1 or (begins and begins[0].start() >= commits[0].start()):
        raise MigrationError(f'Unsupported transaction wrapper in {path.name}')
    sql=re.sub(r'^BEGIN;\s*$', '', sql, flags=re.MULTILINE)
    return re.sub(r'^COMMIT;\s*$', '', sql, flags=re.MULTILINE)

def _tables(cursor):
    cursor.execute("SELECT table_name FROM information_schema.tables WHERE table_schema=current_schema() AND table_type='BASE TABLE'")
    return {row[0] for row in cursor.fetchall()} - {'playearn_schema_migrations'}

def _verify_baseline_names(cursor):
    tables = _tables(cursor)
    if tables != BASELINE_TABLES:
        raise MigrationError('Refusing baseline: table names do not match the initial schema')
    cursor.execute("SELECT table_name,column_name FROM information_schema.columns WHERE table_schema=current_schema()")
    actual={name:set() for name in BASELINE_TABLES}
    for table, column in cursor.fetchall():
        if table in actual: actual[table].add(column)
    for table in BASELINE_TABLES:
        expected=set(Base.metadata.tables[table].columns.keys())
        if actual[table] != expected:
            raise MigrationError(f'Refusing baseline: columns differ for {table}')

def migrate(engine, directory, *, baseline_001=False):
    if engine.dialect.name != 'postgresql':
        raise MigrationError('Migrations require PostgreSQL')
    paths = find_migrations(directory)
    conn=engine.raw_connection()
    applied_now=[]
    try:
        with conn.cursor() as cursor:
            cursor.execute('SELECT pg_advisory_lock(681298754)')
            cursor.execute('''CREATE TABLE IF NOT EXISTS playearn_schema_migrations (
                version INTEGER PRIMARY KEY, filename TEXT NOT NULL,
                sha256 TEXT NOT NULL, applied_at TIMESTAMPTZ NOT NULL DEFAULT NOW())''')
            conn.commit()
            cursor.execute('SELECT version,filename,sha256 FROM playearn_schema_migrations ORDER BY version')
            existing=cursor.fetchall()
            if [r[0] for r in existing] != list(range(1,len(existing)+1)):
                raise MigrationError('Applied migrations are not sequential')
            if len(existing)>len(paths): raise MigrationError('Database is newer than migration files')
            for version, name, stored in existing:
                path=paths[version-1]
                if path.name != name or checksum(path) != stored:
                    raise MigrationError(f'Migration {version:03d} does not match its recorded checksum')
            if not existing and _tables(cursor):
                if not baseline_001:
                    raise MigrationError('Existing untracked schema; explicit baseline is required after backup and review')
                _verify_baseline_names(cursor)
                cursor.execute('INSERT INTO playearn_schema_migrations(version, filename, sha256) VALUES (1,%s,%s)', (paths[0].name,checksum(paths[0])))
                conn.commit()
                existing=[(1,paths[0].name,checksum(paths[0]))]
            for path in paths[len(existing):]:
                version=int(path.name[:3])
                cursor.execute(transaction_body(path))
                cursor.execute('INSERT INTO playearn_schema_migrations(version, filename, sha256) VALUES (%s,%s,%s)', (version,path.name,checksum(path)))
                conn.commit()
                applied_now.append(path.name)
    except BaseException:
        conn.rollback()
        raise
    finally:
        try:
            with conn.cursor() as cursor: cursor.execute('SELECT pg_advisory_unlock(681298754)')
            conn.commit()
        finally: conn.close()
    return applied_now

def main():
    parser=argparse.ArgumentParser(description='Run reviewed PlayEarn PostgreSQL migrations; take and test a backup first.')
    parser.add_argument('--apply', action='store_true', help='explicitly apply migrations')
    parser.add_argument('--baseline-001', action='store_true', help='mark an existing, independently verified 001 schema as applied')
    args=parser.parse_args()
    if not args.apply: parser.error('pass --apply only after taking and testing a backup')
    directory=os.environ.get('PLAYEARN_MIGRATIONS_DIR', str(Path(__file__).resolve().parents[3]/'database'/'migrations'))
    engine=create_engine(get_settings().database_url, pool_pre_ping=True)
    try:
        applied=migrate(engine,directory,baseline_001=args.baseline_001)
        print('Применено:', ', '.join(applied) if applied else 'нет новых миграций')
    finally: engine.dispose()

if __name__ == '__main__': main()
