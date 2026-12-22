import os
import shutil
from pathlib import Path
from uuid import uuid4
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from app.tools.migrate import migrate, MigrationError

URL=os.environ.get('PLAYEARN_TEST_POSTGRES_URL')
pytestmark=pytest.mark.skipif(not URL,reason='dedicated PostgreSQL test DB not configured')
MIGRATIONS=Path(__file__).resolve().parents[2]/'database'/'migrations'

@pytest.fixture
def database():
    if make_url(URL).database != 'playearn_sbp_test': pytest.fail('Unsafe test database name')
    schema='migrationtest_'+uuid4().hex
    admin=create_engine(URL,isolation_level='AUTOCOMMIT')
    with admin.connect() as conn: conn.exec_driver_sql(f'CREATE SCHEMA "{schema}"')
    engine=create_engine(URL,connect_args={'options':f'-csearch_path={schema},public'})
    try: yield engine
    finally:
        engine.dispose()
        with admin.connect() as conn: conn.exec_driver_sql(f'DROP SCHEMA "{schema}" CASCADE')
        admin.dispose()

def test_fresh_migrations_are_idempotent(database):
    assert len(migrate(database,MIGRATIONS)) == 5
    assert migrate(database,MIGRATIONS) == []
    with database.connect() as c:
        assert c.execute(text('SELECT count(*) FROM playearn_schema_migrations')).scalar() == 5

def test_existing_schema_requires_explicit_baseline(database):
    raw=database.raw_connection()
    with raw.cursor() as c: c.execute((MIGRATIONS/'001_initial.sql').read_text())
    raw.commit();raw.close()
    with pytest.raises(MigrationError): migrate(database,MIGRATIONS)
    assert len(migrate(database,MIGRATIONS,baseline_001=True)) == 4
    assert migrate(database,MIGRATIONS) == []

def test_baseline_rejects_changed_schema(database):
    raw=database.raw_connection()
    with raw.cursor() as c:
        c.execute((MIGRATIONS/'001_initial.sql').read_text())
        c.execute('ALTER TABLE users DROP COLUMN referral_code')
    raw.commit();raw.close()
    with pytest.raises(MigrationError): migrate(database,MIGRATIONS,baseline_001=True)

def test_checksum_mismatch_refuses_changes(database,tmp_path):
    shutil.copytree(MIGRATIONS,tmp_path/'migrations')
    path=tmp_path/'migrations'
    migrate(database,path)
    with (path/'002_manual_sbp.sql').open('a') as f: f.write('\n-- altered\n')
    with pytest.raises(MigrationError,match='checksum'): migrate(database,path)

def test_failed_migration_rolls_back(database,tmp_path):
    shutil.copytree(MIGRATIONS,tmp_path/'migrations')
    path=tmp_path/'migrations'
    (path/'006_test.sql').write_text('BEGIN;\nCREATE TABLE temporary_migration_test (id INTEGER);\nINVALID SQL;\nCOMMIT;')
    with pytest.raises(Exception): migrate(database,path)
    with database.connect() as c:
        assert c.execute(text("SELECT to_regclass('temporary_migration_test')")).scalar() is None
        assert c.execute(text('SELECT COUNT(*) FROM playearn_schema_migrations')).scalar() == 5

def test_concurrent_migrators_are_serialized(database):
    barrier=Barrier(2)
    def run(_): barrier.wait(timeout=10); return migrate(database,MIGRATIONS)
    with ThreadPoolExecutor(max_workers=2) as p: results=list(p.map(run, range(2)))
    assert sorted(map(len,results)) == [0,5]
