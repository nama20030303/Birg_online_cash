-- One administrator must claim a request before a bank operation; ambiguous
-- operations keep their funds reserved for reconciliation. Not a bank integration.
BEGIN;
ALTER TABLE manual_sbp_withdrawals DROP CONSTRAINT manual_sbp_withdrawals_status_check;
ALTER TABLE manual_sbp_withdrawals ADD CONSTRAINT ck_sbp_status
 CHECK(status IN ('created','review','approved','processing','uncertain','completed','rejected'));
ALTER TABLE manual_sbp_withdrawals ADD COLUMN processing_admin_id VARCHAR(36) REFERENCES admin_users(id);
ALTER TABLE manual_sbp_withdrawals ADD COLUMN processing_started_at TIMESTAMPTZ;
COMMIT;
