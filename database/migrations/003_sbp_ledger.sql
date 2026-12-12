-- SBP-specific double-entry movements only. Not a general ledger or production approval.
-- Test against a restored backup before deployment; wallet constraints may reject old data.
BEGIN;
ALTER TABLE wallets ALTER COLUMN available_rub SET NOT NULL;
ALTER TABLE wallets ALTER COLUMN frozen_rub SET NOT NULL;
ALTER TABLE wallets ADD CONSTRAINT ck_wallet_available_nonnegative CHECK (available_rub >= 0);
ALTER TABLE wallets ADD CONSTRAINT ck_wallet_frozen_nonnegative CHECK (frozen_rub >= 0);
CREATE TABLE sbp_ledger_entries (
    id VARCHAR(36) PRIMARY KEY,
    event_id VARCHAR(36) NOT NULL REFERENCES manual_sbp_events(id),
    user_id VARCHAR(36) NOT NULL REFERENCES users(id),
    account VARCHAR(16) NOT NULL CHECK (account IN ('available','frozen','settled')),
    amount_rub NUMERIC(18,2) NOT NULL CHECK(amount_rub <> 0),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_sbp_ledger_event_account UNIQUE(event_id,account)
);
CREATE INDEX ix_sbp_ledger_entries_event_id ON sbp_ledger_entries(event_id);
CREATE INDEX ix_sbp_ledger_entries_user_id ON sbp_ledger_entries(user_id);
CREATE FUNCTION prevent_sbp_ledger_change() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'sbp_ledger_entries are append-only'; END; $$;
CREATE TRIGGER no_sbp_ledger_change BEFORE UPDATE OR DELETE ON sbp_ledger_entries
FOR EACH ROW EXECUTE FUNCTION prevent_sbp_ledger_change();
-- Check the event even when no entries were inserted, at transaction commit.
CREATE FUNCTION check_sbp_event_ledger() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE eid VARCHAR(36); event_action VARCHAR(32); event_amount NUMERIC;
        owner_id VARCHAR(36); entry_count INTEGER; matching INTEGER;
BEGIN
 IF TG_TABLE_NAME = 'manual_sbp_events' THEN eid := NEW.id; ELSE eid := NEW.event_id; END IF;
 SELECT e.action, e.amount_rub, w.user_id INTO event_action, event_amount, owner_id
 FROM manual_sbp_events e JOIN manual_sbp_withdrawals w ON w.id = e.withdrawal_id WHERE e.id = eid;
 SELECT COUNT(*), COUNT(*) FILTER (WHERE user_id = owner_id AND (
    (event_action = 'reserve' AND ((account = 'available' AND amount_rub = -event_amount) OR (account = 'frozen' AND amount_rub = event_amount))) OR
    (event_action = 'reject' AND ((account = 'frozen' AND amount_rub = -event_amount) OR (account = 'available' AND amount_rub = event_amount))) OR
    (event_action = 'complete' AND ((account = 'frozen' AND amount_rub = -event_amount) OR (account = 'settled' AND amount_rub = event_amount)))
 )) INTO entry_count, matching FROM sbp_ledger_entries WHERE event_id = eid;
 IF event_action IN ('reserve','reject','complete') THEN
   IF event_amount <= 0 OR entry_count <> 2 OR matching <> 2 THEN
     RAISE EXCEPTION 'SBP event % requires two correct balanced entries', eid;
   END IF;
 ELSIF event_action NOT IN ('review','approve','claim','uncertain') OR entry_count <> 0 THEN
   RAISE EXCEPTION 'invalid SBP event or unexpected ledger entries: %', eid;
 END IF;
 RETURN NULL;
END; $$;
CREATE CONSTRAINT TRIGGER sbp_event_ledger_at_commit
AFTER INSERT ON manual_sbp_events DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION check_sbp_event_ledger();
CREATE CONSTRAINT TRIGGER sbp_entry_balance_at_commit
AFTER INSERT ON sbp_ledger_entries DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION check_sbp_event_ledger();
COMMIT;
