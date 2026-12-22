-- PlayEarn initial schema (PostgreSQL)
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE TABLE users (
  id VARCHAR(36) PRIMARY KEY,
  email VARCHAR(255) UNIQUE NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  is_active BOOLEAN DEFAULT TRUE,
  is_blocked BOOLEAN DEFAULT FALSE,
  email_verified BOOLEAN DEFAULT FALSE,
  email_verification_token VARCHAR(255),
  password_reset_token VARCHAR(255),
  referral_code VARCHAR(32) UNIQUE NOT NULL,
  referred_by VARCHAR(36) REFERENCES users(id),
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW(),
  last_login_at TIMESTAMPTZ
);
CREATE INDEX idx_users_email ON users(email);
CREATE TABLE user_sessions (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) REFERENCES users(id) ON DELETE CASCADE NOT NULL,
  refresh_token_hash VARCHAR(255) NOT NULL,
  user_agent VARCHAR(512),
  ip_address VARCHAR(45),
  expires_at TIMESTAMPTZ NOT NULL,
  revoked BOOLEAN DEFAULT FALSE,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE TABLE user_profiles (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) REFERENCES users(id) ON DELETE CASCADE UNIQUE NOT NULL,
  display_name VARCHAR(128),
  phone VARCHAR(32),
  country VARCHAR(8),
  language VARCHAR(8) DEFAULT 'ru',
  avatar_url VARCHAR(512)
);
CREATE TABLE task_providers (
  id VARCHAR(36) PRIMARY KEY,
  name VARCHAR(128) UNIQUE NOT NULL,
  slug VARCHAR(64) UNIQUE NOT NULL,
  api_key VARCHAR(255),
  secret_key VARCHAR(255),
  bearer_token VARCHAR(512),
  postback_url VARCHAR(512),
  is_active BOOLEAN DEFAULT TRUE,
  config TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE TABLE tasks (
  id VARCHAR(36) PRIMARY KEY,
  provider_id VARCHAR(36) REFERENCES task_providers(id),
  provider_offer_id VARCHAR(128),
  title VARCHAR(512) NOT NULL,
  description TEXT,
  category VARCHAR(64) NOT NULL,
  reward_usd NUMERIC(18,8),
  reward_rub NUMERIC(18,8),
  reward_usdt NUMERIC(18,8),
  estimated_seconds INTEGER,
  url VARCHAR(1024),
  is_active BOOLEAN DEFAULT TRUE,
  popularity INTEGER DEFAULT 0,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE TABLE task_completions (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) REFERENCES users(id) ON DELETE CASCADE NOT NULL,
  task_id VARCHAR(36) REFERENCES tasks(id),
  provider_id VARCHAR(36) REFERENCES task_providers(id),
  provider_trans_id VARCHAR(255),
  status VARCHAR(32) DEFAULT 'started',
  reward_usd NUMERIC(18,8),
  reward_rub NUMERIC(18,8),
  reward_usdt NUMERIC(18,8),
  user_reward_rub NUMERIC(18,8),
  platform_reward_rub NUMERIC(18,8),
  started_at TIMESTAMPTZ,
  completed_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE TABLE provider_postbacks (
  id VARCHAR(36) PRIMARY KEY,
  provider_id VARCHAR(36) REFERENCES task_providers(id),
  trans_id VARCHAR(255) UNIQUE,
  sub_id VARCHAR(255),
  raw_params TEXT,
  signature_valid BOOLEAN DEFAULT FALSE,
  processed BOOLEAN DEFAULT FALSE,
  ip_address VARCHAR(45),
  user_agent VARCHAR(512),
  created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE TABLE wallets (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) REFERENCES users(id) ON DELETE CASCADE UNIQUE NOT NULL,
  available_rub NUMERIC(18,8) DEFAULT 0,
  frozen_rub NUMERIC(18,8) DEFAULT 0,
  pending_rub NUMERIC(18,8) DEFAULT 0,
  total_earned_rub NUMERIC(18,8) DEFAULT 0,
  available_usdt NUMERIC(18,8) DEFAULT 0,
  updated_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE TABLE transactions (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) REFERENCES users(id) ON DELETE CASCADE NOT NULL,
  type VARCHAR(32) NOT NULL,
  amount_rub NUMERIC(18,8) NOT NULL,
  amount_usdt NUMERIC(18,8),
  currency VARCHAR(8) DEFAULT 'RUB',
  balance_after_rub NUMERIC(18,8),
  description TEXT,
  reference_id VARCHAR(255),
  created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE TABLE withdrawals (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) REFERENCES users(id) ON DELETE CASCADE NOT NULL,
  network VARCHAR(32) NOT NULL,
  wallet_address VARCHAR(255) NOT NULL,
  amount_rub NUMERIC(18,8) NOT NULL,
  amount_usdt NUMERIC(18,8) NOT NULL,
  fee_rub NUMERIC(18,8) DEFAULT 0,
  rate_rub_per_usdt NUMERIC(18,8) NOT NULL,
  status VARCHAR(32) DEFAULT 'created',
  admin_note TEXT,
  tx_hash VARCHAR(255),
  provider_ref VARCHAR(255),
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE TABLE referrals (
  id VARCHAR(36) PRIMARY KEY,
  referrer_id VARCHAR(36) REFERENCES users(id) ON DELETE CASCADE NOT NULL,
  referred_id VARCHAR(36) REFERENCES users(id) ON DELETE CASCADE UNIQUE NOT NULL,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE TABLE referral_rewards (
  id VARCHAR(36) PRIMARY KEY,
  referrer_id VARCHAR(36) REFERENCES users(id) ON DELETE CASCADE NOT NULL,
  referred_id VARCHAR(36) REFERENCES users(id) ON DELETE CASCADE NOT NULL,
  amount_rub NUMERIC(18,8) NOT NULL,
  source_completion_id VARCHAR(36),
  created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE TABLE notifications (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) REFERENCES users(id) ON DELETE CASCADE NOT NULL,
  title VARCHAR(255) NOT NULL,
  body TEXT,
  type VARCHAR(64) DEFAULT 'info',
  is_read BOOLEAN DEFAULT FALSE,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE TABLE support_tickets (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) REFERENCES users(id) ON DELETE CASCADE NOT NULL,
  subject VARCHAR(512) NOT NULL,
  category VARCHAR(64) DEFAULT 'general',
  status VARCHAR(32) DEFAULT 'open',
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE TABLE support_messages (
  id VARCHAR(36) PRIMARY KEY,
  ticket_id VARCHAR(36) REFERENCES support_tickets(id) ON DELETE CASCADE NOT NULL,
  sender_id VARCHAR(36),
  is_admin BOOLEAN DEFAULT FALSE,
  body TEXT NOT NULL,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE TABLE admin_users (
  id VARCHAR(36) PRIMARY KEY,
  email VARCHAR(255) UNIQUE NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  role VARCHAR(32) DEFAULT 'admin',
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE TABLE admin_logs (
  id VARCHAR(36) PRIMARY KEY,
  admin_id VARCHAR(36) REFERENCES admin_users(id),
  action VARCHAR(128) NOT NULL,
  target_type VARCHAR(64),
  target_id VARCHAR(64),
  details TEXT,
  ip_address VARCHAR(45),
  created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE TABLE system_settings (
  id VARCHAR(36) PRIMARY KEY,
  key VARCHAR(128) UNIQUE NOT NULL,
  value TEXT,
  updated_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE TABLE exchange_rates (
  id VARCHAR(36) PRIMARY KEY,
  pair VARCHAR(16) DEFAULT 'USDT/RUB',
  rate NUMERIC(18,8) NOT NULL,
  source VARCHAR(64) DEFAULT 'admin',
  created_at TIMESTAMPTZ DEFAULT NOW()
);
