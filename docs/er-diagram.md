# Модель данных Delul

Схема соответствует текущим SQLAlchemy-моделям. Пароли находятся только в Keycloak. Идентичность пользователя — пара keycloak_issuer и keycloak_id.

## Таблицы

| Таблица | Поля |
|---|---|
| categories | id, name, description, created_at |
| users | id, email, full_name, role, group_name, keycloak_id, keycloak_issuer |
| auth_sessions | id, user_id, token_hash, expires_at |
| quizzes | id, title, author_id, category_id, status, results_released_at, time_limit_minutes |
| attempts | id, user_id, quiz_id, status, submitted_at, started_at, deadline_at, last_seen_at, browser_token_hash, focus_count, blocked_reason, question_order, option_order |
| questions | id, quiz_id, text, explanation, position |
| answer_options | id, question_id, text, is_correct, position |
| attempt_events | id, attempt_id, event_id, kind, occurred_at |
| results | id, attempt_id, score, max_score, graded_at |
| attempt_answers | id, attempt_id, question_id, answer_option_id |

## Ограничения и связи

- `categories` UNIQUE (name).
- `users` CHECK `role <> 'student' OR (group_name IS NOT NULL AND length(trim(group_name)) > 0)`.
- `users` CHECK `length(trim(email)) > 0`.
- `users` UNIQUE (email).
- `users` UNIQUE (keycloak_issuer, keycloak_id).
- `users` CHECK `length(trim(full_name)) > 0`.
- `users` CHECK `role IN ('teacher', 'student', 'admin')`.
- `users` CHECK `(keycloak_id IS NULL AND keycloak_issuer IS NULL) OR (keycloak_id IS NOT NULL AND keycloak_issuer IS NOT NULL)`.
- `auth_sessions.user_id` → `users.id`; ON DELETE CASCADE.
- `auth_sessions` UNIQUE (token_hash).
- `quizzes.category_id` → `categories.id`; ON DELETE RESTRICT.
- `quizzes.author_id` → `users.id`; ON DELETE RESTRICT.
- `quizzes` CHECK `time_limit_minutes BETWEEN 1 AND 180`.
- `quizzes` CHECK `results_released_at IS NULL OR status = 'closed'`.
- `quizzes` CHECK `status IN ('draft', 'published', 'closed')`.
- `attempts.quiz_id` → `quizzes.id`; ON DELETE RESTRICT.
- `attempts.user_id` → `users.id`; ON DELETE RESTRICT.
- `attempts` UNIQUE (user_id, quiz_id).
- `attempts` CHECK `(status = 'in_progress' AND submitted_at IS NULL) OR (status IN ('submitted', 'blocked', 'expired') AND submitted_at IS NOT NULL)`.
- `attempts` CHECK `status IN ('in_progress', 'submitted', 'blocked', 'expired')`.
- `questions.quiz_id` → `quizzes.id`; ON DELETE RESTRICT.
- `questions` UNIQUE (quiz_id, position).
- `answer_options.question_id` → `questions.id`; ON DELETE RESTRICT.
- `answer_options` UNIQUE (question_id, position).
- `answer_options` CHECK `position >= 1`.
- `attempt_events.attempt_id` → `attempts.id`; ON DELETE RESTRICT.
- `attempt_events` UNIQUE (attempt_id, event_id).
- `results.attempt_id` → `attempts.id`; ON DELETE RESTRICT.
- `results` CHECK `max_score >= 0`.
- `results` CHECK `score >= 0 AND score <= max_score`.
- `results` UNIQUE (attempt_id).
- `attempt_answers.answer_option_id` → `answer_options.id`; ON DELETE RESTRICT.
- `attempt_answers.attempt_id` → `attempts.id`; ON DELETE RESTRICT.
- `attempt_answers.question_id` → `questions.id`; ON DELETE RESTRICT.
- `attempt_answers` UNIQUE (attempt_id, question_id).

## ER-диаграмма

```mermaid
erDiagram
    categories {
        uuid id PK
        string name
        string description
        string created_at
    }
    users {
        uuid id PK
        string email
        string full_name
        string role
        string group_name
        uuid keycloak_id
        string keycloak_issuer
    }
    auth_sessions {
        uuid id PK
        uuid user_id FK
        string token_hash
        string expires_at
    }
    quizzes {
        uuid id PK
        string title
        uuid author_id FK
        uuid category_id FK
        string status
        string results_released_at
        int time_limit_minutes
    }
    attempts {
        uuid id PK
        uuid user_id FK
        uuid quiz_id FK
        string status
        string submitted_at
        string started_at
        string deadline_at
        string last_seen_at
        string browser_token_hash
        int focus_count
        string blocked_reason
        string question_order
        string option_order
    }
    questions {
        uuid id PK
        uuid quiz_id FK
        string text
        string explanation
        int position
    }
    answer_options {
        uuid id PK
        uuid question_id FK
        string text
        string is_correct
        int position
    }
    attempt_events {
        uuid id PK
        uuid attempt_id FK
        uuid event_id
        string kind
        string occurred_at
    }
    results {
        uuid id PK
        uuid attempt_id FK
        int score
        int max_score
        string graded_at
    }
    attempt_answers {
        uuid id PK
        uuid attempt_id FK
        uuid question_id FK
        uuid answer_option_id FK
    }
    users ||--o{ auth_sessions : "user_id"
    categories ||--o{ quizzes : "category_id"
    users ||--o{ quizzes : "author_id"
    quizzes ||--o{ attempts : "quiz_id"
    users ||--o{ attempts : "user_id"
    quizzes ||--o{ questions : "quiz_id"
    questions ||--o{ answer_options : "question_id"
    attempts ||--o{ attempt_events : "attempt_id"
    attempts ||--o{ results : "attempt_id"
    answer_options ||--o{ attempt_answers : "answer_option_id"
    attempts ||--o{ attempt_answers : "attempt_id"
    questions ||--o{ attempt_answers : "question_id"
```

auth_sessions — неиспользуемая таблица прежней cookie-авторизации, сохранённая для совместимости истории. API не принимает её cookie. Новые входы выполняются через Keycloak.
Многие студенты проходят многие тесты через промежуточную таблицу attempts. UNIQUE(user_id, quiz_id) ограничивает прохождение одной попыткой.
