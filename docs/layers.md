# Карта слоёв

```mermaid
flowchart LR
    B["Браузер"] --> R["Router"]
    R --> S["Schema / Service"]
    S --> Q["Repository"]
    Q --> M["Model: PostgreSQL"]
    C["Core: config, database, JWT"] -.-> R
    C -.-> Q
```

| Слой | Преподаватель создаёт тест | Студент проходит тест |
|---|---|---|
| Router | POST /api/quizzes, teacher/admin | POST /api/quizzes/{quiz_id}/attempts, student |
| Schema | QuizCreate → QuizRead | AttemptStart → защищённая попытка |
| Service | Авторство, вопросы, состояние черновика | Одна попытка, сроки, сохранение ответов |
| Repository | Создать quiz и вложенные questions | Создать attempts, записать attempt_answers |
| Model | users, categories, quizzes, questions, answer_options | attempts, attempt_answers, results, attempt_events |
| Ошибка → HTTP | Неверные поля → 422; student → 403 | Повторное начало → 409; нет токена → 401 |

Router не выполняет SQL. Service не зависит от HTTP. Пароли обрабатывает Keycloak, секреты находятся в .env. PATCH не затирает отсутствующие поля; транзакция обеспечивает целостность записи.
