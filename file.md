
# структура

gpthub/
├── README.md                          # Документация проекта
├── LICENSE                            # Лицензия
├── .env.example                       # Шаблон переменных окружения
├── .gitignore                         # Игнорируемые файлы
├── docker-compose.yml                 # Docker Compose конфигурация
├── docker-compose.prod.yml            # Production конфигурация
│
├── backend/
│   ├── Dockerfile                     # Docker образ бэкенда
│   ├── requirements.txt               # Python зависимости
│   ├── pyproject.toml                 # Python проект конфигурация
│   │
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                    # Точка входа FastAPI
│   │   ├── config.py                  # Конфигурация приложения
│   │   │
│   │   ├── api/                       # API endpoints
│   │   │   ├── __init__.py
│   │   │   ├── v1/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── chat.py            # Чат endpoints
│   │   │   │   ├── models.py          # Модели endpoints
│   │   │   │   ├── files.py           # Файлы endpoints
│   │   │   │   ├── search.py          # Поиск endpoints
│   │   │   │   ├── memory.py          # Память endpoints
│   │   │   │   └── health.py          # Healthcheck endpoints
│   │   │   │
│   │   │   └── dependencies.py        # FastAPI зависимости
│   │   │
│   │   ├── core/                      # Ядро системы
│   │   │   ├── __init__.py
│   │   │   ├── security.py            # Безопасность и авторизация
│   │   │   ├── exceptions.py          # Кастомные исключения
│   │   │   └── logging.py             # Конфигурация логирования
│   │   │
│   │   ├── models/                    # SQLAlchemy модели
│   │   │   ├── __init__.py
│   │   │   ├── user.py                # Модель пользователя
│   │   │   ├── chat.py                # Модель чата
│   │   │   ├── message.py             # Модель сообщения
│   │   │   ├── memory.py              # Модель долгосрочной памяти
│   │   │   └── file.py                # Модель файла
│   │   │
│   │   ├── services/                  # Бизнес логика
│   │   │   ├── __init__.py
│   │   │   ├── mws_gpt_client.py      # MWS GPT API клиент
│   │   │   ├── chat_service.py        # Сервис чата
│   │   │   ├── voice_service.py       # Сервис голоса
│   │   │   ├── image_service.py       # Сервис изображений
│   │   │   ├── file_service.py        # Сервис файлов
│   │   │   ├── search_service.py      # Сервис поиска
│   │   │   ├── web_parser_service.py  # Сервис парсинга
│   │   │   ├── memory_service.py      # Сервис памяти
│   │   │   └── router_service.py      # Сервис маршрутизации
│   │   │
│   │   ├── orchestrator/              # Оркестрация запросов
│   │   │   ├── __init__.py
│   │   │   ├── request_orchestrator.py # Оркестратор запросов
│   │   │   ├── model_router.py        # Маршрутизатор моделей
│   │   │   ├── context_manager.py     # Менеджер контекста
│   │   │   └── memory_manager.py      # Менеджер памяти
│   │   │
│   │   ├── rag/                       # RAG система
│   │   │   ├── __init__.py
│   │   │   ├── embedder.py            # Создание эмбеддингов
│   │   │   ├── vector_store.py        # Векторное хранилище
│   │   │   ├── retriever.py           # Поиск релевантного контекста
│   │   │   └── chunker.py             # Разбиение текста на чанки
│   │   │
│   │   ├── processors/                # Обработчики контента
│   │   │   ├── __init__.py
│   │   │   ├── text_processor.py      # Обработка текста
│   │   │   ├── audio_processor.py     # Обработка аудио
│   │   │   ├── image_processor.py     # Обработка изображений
│   │   │   ├── file_processor.py      # Обработка файлов
│   │   │   └── link_processor.py      # Обработка ссылок
│   │   │
│   │   └── utils/                     # Утилиты
│   │       ├── __init__.py
│   │       ├── helpers.py             # Вспомогательные функции
│   │       └── validators.py          # Валидаторы
│   │
│   ├── tests/                         # Тесты
│   │   ├── __init__.py
│   │   ├── conftest.py                # Pytest конфигурация
│   │   ├── test_api/                  # API тесты
│   │   ├── test_services/             # Сервис тесты
│   │   └── test_orchestrator/         # Оркестратор тесты
│   │
│   └── migrations/                    # Alembic миграции
│       ├── env.py
│       ├── script.py.mako
│       └── versions/
│
├── frontend/
│   ├── Dockerfile                     # Docker образ фронтенда
│   ├── package.json                   # Node.js зависимости
│   ├── tsconfig.json                  # TypeScript конфигурация
│   ├── vite.config.ts                 # Vite конфигурация
│   │
│   ├── src/
│   │   ├── main.tsx                   # Точка входа
│   │   ├── App.tsx                    # Корневой компонент
│   │   │
│   │   ├── components/                # React компоненты
│   │   │   ├── chat/                  # Чат компоненты
│   │   │   │   ├── ChatWindow.tsx
│   │   │   │   ├── MessageList.tsx
│   │   │   │   ├── MessageInput.tsx
│   │   │   │   └── ModelSelector.tsx
│   │   │   │
│   │   │   ├── voice/                 # Голос компоненты
│   │   │   │   ├── VoiceRecorder.tsx
│   │   │   │   ├── VoicePlayer.tsx
│   │   │   │   └── VoiceVisualizer.tsx
│   │   │   │
│   │   │   ├── image/                 # Изображение компоненты
│   │   │   │   ├── ImageUploader.tsx
│   │   │   │   ├── ImagePreview.tsx
│   │   │   │   └── ImageGenerator.tsx
│   │   │   │
│   │   │   ├── file/                  # Файл компоненты
│   │   │   │   ├── FileUploader.tsx
│   │   │   │   ├── FileList.tsx
│   │   │   │   └── FilePreview.tsx
│   │   │   │
│   │   │   ├── memory/                # Память компоненты
│   │   │   │   ├── MemoryPanel.tsx
│   │   │   │   └── ContextViewer.tsx
│   │   │   │
│   │   │   └── common/                # Общие компоненты
│   │   │       ├── Button.tsx
│   │   │       ├── Modal.tsx
│   │   │       └── Loading.tsx
│   │   │
│   │   ├── hooks/                     # Custom React hooks
│   │   │   ├── useChat.ts
│   │   │   ├── useVoice.ts
│   │   │   ├── useImage.ts
│   │   │   ├── useFile.ts
│   │   │   └── useMemory.ts
│   │   │
│   │   ├── services/                  # API сервисы
│   │   │   ├── api.ts                 # API клиент
│   │   │   ├── chat.service.ts
│   │   │   ├── voice.service.ts
│   │   │   ├── image.service.ts
│   │   │   ├── file.service.ts
│   │   │   └── memory.service.ts
│   │   │
│   │   ├── stores/                    # Zustand stores
│   │   │   ├── chat.store.ts
│   │   │   ├── voice.store.ts
│   │   │   ├── image.store.ts
│   │   │   └── memory.store.ts
│   │   │
│   │   ├── types/                     # TypeScript типы
│   │   │   ├── chat.types.ts
│   │   │   ├── api.types.ts
│   │   │   └── common.types.ts
│   │   │
│   │   ├── utils/                     # Утилиты
│   │   │   ├── formatters.ts
│   │   │   ├── validators.ts
│   │   │   └── constants.ts
│   │   │
│   │   └── styles/                    # Стили
│   │       ├── global.css
│   │       └── components/
│   │
│   └── public/                        # Статические файлы
│       ├── index.html
│       └── assets/
│
├── docs/                              # Документация
│   ├── architecture.md
│   ├── api.md
│   └── deployment.md
│
└── scripts/                           # Скрипты
    ├── setup.sh
    ├── deploy.sh
    └── test.sh




# стек технологий 

Frontend:
  Framework: React 18+
  Language: TypeScript 5+
  UI Library: OpenWebUI Components (fork)
  State Management: Zustand
  HTTP Client: Axios
  Voice: Web Speech API + MediaRecorder

Backend:
  Framework: FastAPI 0.100+
  Language: Python 3.10+
  Async Runtime: asyncio + uvicorn
  Task Queue: Celery + Redis (опционально)
  API Spec: OpenAPI 3.0

Database:
  Primary: PostgreSQL 15+
  Vector: ChromaDB 0.4+ (для RAG)
  Cache: Redis 7+ (для сессий и кэша)
  Files: MinIO/S3 (для загруженных файлов)

Infrastructure:
  Container: Docker 24+
  Orchestration: Docker Compose
  Reverse Proxy: Nginx
  Monitoring: Prometheus + Grafana (опционально)

External APIs:
  AI: MWS GPT API (https://api.gpt.mws.ru/v1/)
  Search: Yandex Search API / Google Custom Search
  Web Parser: BeautifulSoup4 + httpx