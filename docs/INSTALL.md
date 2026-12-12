# Локальный запуск для разработки

Только закрытое окружение; публичный запуск и реальные средства запрещены до завершения SECURITY.md. Нужны Docker Compose либо Python 3.11 и Node.js 22. Для Docker: `cp .env.example .env`, замените значения POSTGRES_PASSWORD (буквы/цифры), JWT_SECRET и SECRET_KEY случайными уникальными значениями, затем `./infrastructure/scripts/start.sh`. Сайт: http://localhost:8080. Nginx слушает только localhost; HTTPS и production-конфигурации пока нет. Миграция SQL применяется только при первом создании тома PostgreSQL. Проверка Docker в среде разработки не проводилась.

Без Docker для локального эксперимента:

```
python3 -m venv .venv
.venv/bin/pip install -r backend/requirements.txt
cd backend
export DATABASE_URL=sqlite:///./local.db JWT_SECRET=local-experiment-only
../.venv/bin/python -c 'from app.database import Base, engine; import app.models; Base.metadata.create_all(engine)'
../.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
```

В другом терминале: `cd frontend && npm ci && npm run dev`. Открыть http://localhost:3000. SQLite используется только в разработке и тестах, не подтверждает поведение блокировок PostgreSQL.

Резервное копирование: `infrastructure/scripts/backup.sh` создаёт незашифрованный дамп (права 600) в backups; дополнительно организуйте шифрование, хранение вне сервера и проверку восстановления. Пример восстановления в **отдельную пустую тестовую БД**: `docker compose exec -T db pg_restore -U playearn -d playearn < backups/FILE.dump`. Это не проверялось в данной среде. Обновления: сначала backup и тест восстановления, проверка миграций и тестов, затем пересборка `docker compose up -d --build`; автоматическая система версионирования миграций ещё не готова.
