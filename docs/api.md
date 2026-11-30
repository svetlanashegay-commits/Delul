# API и матрица прав

Все защищённые маршруты требуют Bearer access token Keycloak. Без токена или при неверной подписи/iss/aud/exp — 401; нет нужной роли — 403; сервер ключей недоступен — 503. Роли изменяются только в Keycloak. Регистрация и восстановление пароля выполняются на странице Keycloak.

| Метод | Путь | Кто | Ответ | Story | Таблицы |
|---|---|---|---|---|---|
| GET | /api/health | Анонимный | 200, services.database=up/down; status=ok/degraded | Служебный | SELECT 1 (без таблиц) |
| GET | /api/auth/me | student, teacher, admin | 200; профиль создаётся по issuer и sub | Служебный | users |
| GET | /api/users | admin | 200, список с limit/offset | Служебный | users |
| GET | /api/users/{user_id} | admin | 200 / 404 | Служебный | users |
| PATCH | /api/users/{user_id} | admin | 200, имя/группа; роль менять нельзя (400) | Служебный | users |
| DELETE | /api/users/{user_id} | admin | 204; себя удалить нельзя (400) | Служебный | users |
| GET | /api/quizzes | student, teacher, admin | 200; student — опубликованные, teacher — свои и опубликованные, admin — все | US-1 | quizzes, questions, answer_options, categories, users |
| POST | /api/quizzes | teacher, admin | 201 | US-1 | quizzes, questions, answer_options, categories, users |
| GET | /api/quizzes/{quiz_id} | student, teacher, admin | 200 / 404; студенту не выдаются правильные ответы | US-1 | quizzes, questions, answer_options, categories, users |
| PATCH | /api/quizzes/{quiz_id} | teacher-владелец, admin | 200; чужой — 403 | US-1 | quizzes, questions, answer_options, categories, users |
| DELETE | /api/quizzes/{quiz_id} | teacher-владелец, admin | 204; чужой — 403 | US-1 | quizzes, questions, answer_options, categories, users |
| POST | /api/quizzes/{quiz_id}/questions | teacher-владелец, admin | 201; опубликованный тест — 400 | US-1 | questions, answer_options, quizzes |
| PATCH | /api/questions/{question_id} | teacher-владелец, admin | 200 | US-1 | questions, answer_options, quizzes |
| DELETE | /api/questions/{question_id} | teacher-владелец, admin | 204 | US-1 | questions, answer_options, quizzes |
| POST | /api/quizzes/{quiz_id}/publish | teacher-владелец, admin | 200; без вопросов — 400 | US-1 | quizzes, questions, answer_options, categories, users |
| POST | /api/quizzes/{quiz_id}/attempts | student | 201; accepted_rules=true; повторная попытка — 409 | US-2, US-3, US-4 | attempts, attempt_answers, results, attempt_events, quizzes, users |
| GET | /api/attempts/me | student | 200, собственные попытки | US-2, US-3, US-4 | attempts, attempt_answers, results, attempt_events, quizzes, users |
| GET | /api/attempts/{attempt_id} | student-владелец | 200; X-Attempt-Token | US-2, US-3, US-4 | attempts, attempt_answers, results, attempt_events, quizzes, users |
| PATCH | /api/attempts/{attempt_id}/answers | student-владелец | 200; attempt_token | US-2, US-3, US-4 | attempts, attempt_answers, results, attempt_events, quizzes, users |
| POST | /api/attempts/{attempt_id}/heartbeat | student-владелец | 200; attempt_token | US-2, US-3, US-4 | attempts, attempt_answers, results, attempt_events, quizzes, users |
| POST | /api/attempts/{attempt_id}/events | student-владелец | 200; attempt_token | US-2, US-3, US-4 | attempts, attempt_answers, results, attempt_events, quizzes, users |
| POST | /api/attempts/{attempt_id}/submit | student-владелец | 200; attempt_token | US-2, US-3, US-4 | attempts, attempt_answers, results, attempt_events, quizzes, users |
| GET | /api/quizzes/{quiz_id}/attempts | teacher-владелец, admin | 200, результаты и события | US-2, US-3, US-4 | attempts, attempt_answers, results, attempt_events, quizzes, users |

Связь данных: users → quizzes → questions → answer_options; users и quizzes → attempts → attempt_answers/results/attempt_events. categories группирует quizzes. Старые auth_sessions не используются для авторизации; сохранены в истории БД без активных cookie endpoints. Все таблицы описаны в er-diagram.md.

## AI-разбор

GET /api/attempts/{attempt_id}/review — собственные опубликованные результаты. POST /api/attempts/{attempt_id}/questions/{question_id}/explanation — пояснение на ko/kk/en/ru и уточняющий вопрос. Только student-владелец; до открытия результатов 409, чужая попытка 404. AI не меняет оценку. Таблицы: attempts, quizzes, questions, answer_options, attempt_answers. Истории: US-4.

POST /api/ai/generate-questions — teacher/admin, student 403. Текст 50–6000 символов, count 1–10, language kk/ru/en/ko. Возвращает source, questions, warning, prompt_version; черновик не записывается в таблицы. Спецификация: ai-feature-spec.md.
