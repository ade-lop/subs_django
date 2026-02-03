# Subscription Service (Django)

Сервис управления подписками пользователей.

## Возможности
- CRUD для тарифных планов (Plan)
- Создание подписки (Subscription) по plan_id и user_id
- Статусы подписки:
  - PENDING_PAYMENT
  - ACTIVE
  - CANCELLED
  - REFUND_REQUESTED
  - REFUNDED
- Админка Django для управления планами/подписками
- OpenAPI/Swagger документация
- Kafka + Zookeeper в docker-compose как инфраструктурная заготовка (producer/worker пока не реализованы)

---

### Запуск
```bash
docker compose up --build
