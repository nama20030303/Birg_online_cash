"""Prepare a separate LOCAL sandbox; data and money here are fictitious."""
import sys
from decimal import Decimal
from getpass import getpass
import pyotp
from app.security.sandbox_mfa import initialize_key
from app.security.admin_mfa import enroll
from app.config import get_settings
from app.security.sandbox import sandbox_enabled
from app.security.passwords import hash_password
from app.database import Base, engine, SessionLocal
from app.models.user import User, AdminUser
from app.models.finance import Wallet
import app.models  # noqa: register all models

if not sandbox_enabled(get_settings()):
    raise SystemExit('Sandbox disabled or incorrect database. No action taken.')

def initialize():
    initialize_key()
    Base.metadata.create_all(engine)
    print('Изолированная тестовая БД создана. Реальные данные и деньги запрещены.')

def create_admin():
    email = input('Тестовый email администратора: ').strip().lower()
    password = getpass('Тестовый пароль администратора (не отображается): ')
    if not email or not 12 <= len(password.encode()) <= 72:
        raise SystemExit('Укажите email и пароль от 12 до 72 байт.')
    with SessionLocal() as db:
        if db.query(AdminUser).filter_by(email=email).first():
            raise SystemExit('Такой администратор уже существует. Создайте новый тестовый аккаунт.')
        secret = pyotp.random_base32()
        print('Добавьте этот тестовый ключ в приложение-аутентификатор вручную:')
        print(secret)
        print('Не отправляйте ключ или код никому, включая чат.')
        otp = getpass('Введите текущий 6-значный код из приложения: ')
        if len(otp) != 6 or not otp.isascii() or not otp.isdigit() or not pyotp.TOTP(secret).verify(otp, valid_window=1):
            raise SystemExit('Неверный код; тестовый администратор не создан.')
        admin = AdminUser(email=email, password_hash=hash_password(password), role='admin', is_active=True)
        db.add(admin)
        db.flush()
        enroll(db, admin.id, initialize_key(), secret)
        db.commit()
    print('Тестовый администратор с MFA создан.')

def fund_test_user():
    email = input('Тестовый email существующего пользователя: ').strip().lower()
    with SessionLocal() as db:
        user = db.query(User).filter_by(email=email).first()
        if not user: raise SystemExit('Пользователь не найден. Зарегистрируйте тестового пользователя.')
        wallet = db.query(Wallet).filter_by(user_id=user.id).one()
        if wallet.frozen_rub != 0:
            raise SystemExit('Сначала завершите или отклоните тестовые заявки с резервом.')
        wallet.available_rub = Decimal('500.00')
        db.commit()
    print('Тестовый баланс установлен в 500 условных рублей. Это не деньги.')

if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1] not in ('init', 'admin', 'fund-test-user'):
        raise SystemExit('Использование: python -m app.tools.sbp_sandbox init|admin|fund-test-user')
    {'init':initialize, 'admin':create_admin, 'fund-test-user':fund_test_user}[sys.argv[1]]()
