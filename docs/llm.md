# Локальный LLM-клиент

Настройки: LLM_PROVIDER=ollama (или fake), LLM_BASE_URL=http://127.0.0.1:11434, LLM_MODEL=qwen2.5:3b, LLM_TIMEOUT_SECONDS=30. Значения перечислены в корневом .env.example; секреты не нужны.

OllamaClient отправляет POST /api/chat: messages, format со схемой, stream=false, options.temperature=0.2. Ответ — JSON-объект; ошибки транспорта, статуса и разбора преобразуются в LLMError. Проверку предметной схемы и AI-функцию проекта нужно реализовать на следующем этапе.

status() проверяет /api/tags: up — модель есть, model-missing — сервер есть, модели нет, down — сервер или его ответ недоступны. Health включает services.llm; при сбое возвращает HTTP 200 и status=degraded. FakeLLMClient возвращает постоянный тестовый JSON и не обращается к сети.

Новые зависимости не добавлены. Тесты используют httpx.MockTransport; не требуют запущенной Ollama. Автоматического скрытого перехода с ollama на fake нет.
