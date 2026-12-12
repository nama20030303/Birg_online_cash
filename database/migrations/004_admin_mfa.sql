-- MFA account/session tables. This migration does not enable administrative routes.
BEGIN;
CREATE TABLE admin_security (
 id VARCHAR(36) PRIMARY KEY,
 admin_id VARCHAR(36) NOT NULL UNIQUE REFERENCES admin_users(id),
 totp_secret_ciphertext VARCHAR(512) NOT NULL,
 last_totp_counter BIGINT NOT NULL DEFAULT -1,
 created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TABLE admin_sessions (
 id VARCHAR(36) PRIMARY KEY,
 admin_id VARCHAR(36) NOT NULL REFERENCES admin_users(id),
 token_hash VARCHAR(64) NOT NULL UNIQUE,
 expires_at TIMESTAMPTZ NOT NULL,
 revoked BOOLEAN NOT NULL DEFAULT FALSE,
 created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX ix_admin_sessions_admin_id ON admin_sessions(admin_id);
COMMIT;
