-- Experimental/manual operation. Back up first; do not enable production payouts.
-- Apply once under a migration owner; schema migration versioning remains unfinished.
BEGIN;
CREATE TABLE manual_sbp_withdrawals (
 id VARCHAR(36) PRIMARY KEY,
 user_id VARCHAR(36) NOT NULL REFERENCES users(id),
 request_key VARCHAR(36) NOT NULL,
 phone VARCHAR(12) NOT NULL,
 bank_name VARCHAR(120) NOT NULL,
 amount_rub NUMERIC(18,2) NOT NULL CHECK(amount_rub > 0),
 status VARCHAR(16) NOT NULL CHECK(status IN ('created','review','approved','completed','rejected')),
 bank_reference VARCHAR(128), decision_note VARCHAR(500),
 created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
 CONSTRAINT uq_sbp_user_request UNIQUE(user_id,request_key),
 CONSTRAINT uq_sbp_bank_reference UNIQUE(bank_reference)
);
CREATE INDEX ix_manual_sbp_withdrawals_user_id ON manual_sbp_withdrawals(user_id);
CREATE TABLE manual_sbp_events (
 id VARCHAR(36) PRIMARY KEY,
 withdrawal_id VARCHAR(36) NOT NULL REFERENCES manual_sbp_withdrawals(id),
 actor_id VARCHAR(36) NOT NULL,
 action VARCHAR(32) NOT NULL,
 amount_rub NUMERIC(18,2) NOT NULL,
 created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX ix_manual_sbp_events_withdrawal_id ON manual_sbp_events(withdrawal_id);
-- Guard event history even if an application role attempts to change it.
CREATE FUNCTION prevent_sbp_event_change() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'manual_sbp_events are append-only'; END; $$;
CREATE TRIGGER no_sbp_event_change BEFORE UPDATE OR DELETE ON manual_sbp_events
FOR EACH ROW EXECUTE FUNCTION prevent_sbp_event_change();
COMMIT;
