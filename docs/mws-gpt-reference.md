# MWS GPT — Справочник платформы

> MWS GPT (ex. LLMOps Platform) — облачная B2B-платформа MTS Web Services для работы с большими языковыми моделями. Поддерживает **100% OpenAI API spec**. Экспортировано: 04/02/2026.

---

## Быстрый старт

**Base URL:** `https://api.gpt.mws.ru/v1/`

**Аутентификация:** Bearer-токен в заголовке

```http
Authorization: Bearer sk-<ваш_ключ>
```

**Пример запроса (Python):**

```python
from openai import OpenAI

client = OpenAI(
    api_key="sk-<ваш_ключ>",
    base_url="https://api.gpt.mws.ru/v1/"
)

response = client.chat.completions.create(
    model="Qwen3-235B-A22B-Instruct-2507-FP8",
    messages=[{"role": "user", "content": "Привет!"}]
)
print(response.choices[0].message.content)
```

**curl:**

```bash
curl https://api.gpt.mws.ru/v1/chat/completions \
  -H "Authorization: Bearer sk-<ваш_ключ>" \
  -H "Content-Type: application/json" \
  -d '{"model":"Qwen3-235B-A22B-Instruct-2507-FP8","messages":[{"role":"user","content":"Привет!"}]}'
```

---

## Список моделей

Актуальный список: `GET /v1/models` или через UI `https://ui.llmops.mts-corp.ru/login`

### Text-to-Text (LLM)

| Модель | Внутренняя | AVG OUT TPS | Вх. 1000 токенов | Вых. 1000 токенов |
|--------|-----------|-------------|-----------------|------------------|
| `Qwen3-235B-A22B-Instruct-2507-FP8` | ✅ | soon | н/д | н/д |
| `qwen3-235b-a22b-instruct` | ✅ | 2728 tok/s | 1,00 ₽ | 1,00 ₽ |
| `qwen3-coder-480b-a35b` | ✅ | 8315 tok/s | 1,70 ₽ | 1,70 ₽ |
| `qwen3-coder-next` | ✅ | soon | — | — |
| `qwen3.5-35b-a3b` | ✅ | soon | — | — |
| `Qwen3.5-397B-A17B-FP8` | ✅ | soon | — | — |
| `kimi-k2-instruct` | ✅ | 1318 tok/s | 3,00 ₽ | 3,00 ₽ |
| `glm-4.6-357b` | ✅ | 1792 tok/s | 1,90 ₽ | 1,90 ₽ |
| `gpt-oss-120b` | ✅ | 2721 tok/s | 0,75 ₽ | 0,75 ₽ |
| `gpt-oss-20b` | ✅ | 3858 tok/s | 0,55 ₽ | 0,55 ₽ |
| `deepseek-r1-distill-qwen-14b` | ✅ | 1995 tok/s | 0,90 ₽ | 0,90 ₽ |
| `deepseek-coder` | ✅ | 2742 tok/s | н/д | н/д |
| `devstral-small` | ✅ | 1614 tok/s | 0,70 ₽ | 0,70 ₽ |
| `mts-anya` | ✅ | 1376 tok/s | 0,92 ₽ | 0,92 ₽ |
| `qwen-coder-7b` | ✅ | 3328 tok/s | н/д | н/д |
| `cotype-pro-2.5` | ✅ | 1024 tok/s | н/д | н/д |
| `cotype-pro` | ✅ | — | н/д | н/д |
| `deepseek-chat` | ❌ | — | 0,05 ₽ | 0,22 ₽ |
| `deepseek-reasoner` | ❌ | — | 0,11 ₽ | 0,44 ₽ |
| `gpt-3.5-turbo` | ❌ | — | 0,60 ₽ | 1,20 ₽ |
| `gpt-4` | ❌ | — | 6,00 ₽ | 12,00 ₽ |
| `gpt-4-turbo` | ❌ | — | 2,00 ₽ | 6,00 ₽ |
| `gpt-o3-mini` | ❌ | — | 0,22 ₽ | 0,88 ₽ |
| `claude-4-sonnet` | ❌ | — | 0,60 ₽ | 3,00 ₽ |
| `claude-4-opus` | ❌ | — | 3,00 ₽ | 15,00 ₽ |
| `claude-4-6-opus` | ❌ | — | 2,00 ₽ | 7,50 ₽ |
| `claude-4-5-opus` | ❌ | — | 1,00 ₽ | 5,00 ₽ |
| `claude-3-7-sonnet` | ❌ | — | 0,60 ₽ | 3,00 ₽ |
| `claude-3-5-sonnet` | ❌ | — | 0,60 ₽ | 3,00 ₽ |
| `claude-3-5-haiku` | ❌ | — | 0,16 ₽ | 0,80 ₽ |
| `gpt-4o` | ❌ | — | 0,50 ₽ | 2,00 ₽ |
| `gpt-4o-mini` | ❌ | — | 0,03 ₽ | 0,12 ₽ |
| `gpt-5` | ❌ | — | 0,25 ₽ | 2,00 ₽ |
| `grok-4` | ❌ | — | 0,60 ₽ | 3,00 ₽ |
| `grok-4-1-fast-reasoning` | ❌ | — | 0,04 ₽ | 0,10 ₽ |
| `qwen-max` | ❌ | — | н/д | н/д |
| `qwen-plus` | ❌ | — | н/д | н/д |
| `qwen-turbo` | ❌ | — | н/д | н/д |

### Text-to-Image ⚠️ используй `chat.completions`, НЕ `images.generate`

> MWS GPT image-gen модели **не поддерживают** стандартный endpoint `/v1/images/generations`.
> Генерация изображений выполняется через `POST /v1/chat/completions` с передачей промпта в сообщении.

```python
response = client.chat.completions.create(
    model="qwen-image",
    messages=[{"role": "user", "content": "Нарисуй закат над морем"}]
)
# Ответ содержит markdown с изображением или URL
image_markdown = response.choices[0].message.content
```

| Модель | Внутренняя | Примечание |
|--------|-----------|------------|
| `qwen-image` | ✅ | Основная модель генерации |
| `qwen-image-lightning` | — | Быстрая версия |
| `sd3.5-large-image` | ✅ | Stable Diffusion 3.5 Large |
| `sdxl-lightning-image` | ✅ | SDXL Lightning |
| `z-image-turbo` | ✅ | Z-image turbo |

### VLM (Vision Language Models)

> Анализ изображений через стандартный `chat.completions` с передачей `image_url` в content.

| Модель | Внутренняя | Примечание |
|--------|-----------|------------|
| `cotype-pro-vl-32b` | ✅ | Основная VLM для анализа изображений |
| `qwen2.5-vl-32b-instruct` | ✅ | — |
| `qwen2.5-vl-7b-instruct` | ✅ | — |
| `qwen3.5-35b-a3b` (image-text-to-text) | ✅ | — |
| `gpt-4o` | ❌ | — |
| `gpt-5` | ❌ | — |
| `claude-4-5-haiku-20251001` | ❌ | image-text-to-text |
| `cotype-pro-vl-32b` | ✅ | 448 tok/s |

```python
response = client.chat.completions.create(
    model="cotype-pro-vl-32b",
    messages=[{
        "role": "user",
        "content": [
            {"type": "text", "text": "Что на этом изображении?"},
            {"type": "image_url", "image_url": {"url": "https://example.com/image.jpg"}}
        ]
    }]
)
```

### Embeddings

| Модель | Внутренняя | Вх. 1000 токенов |
|--------|-----------|-----------------|
| `bge-m3` | ✅ | 0,01 ₽ |

```python
response = client.embeddings.create(
    model="bge-m3",
    input="Текст для эмбеддинга"
)
vector = response.data[0].embedding
```

### Audio (ASR / STT)

| Модель | Тип | Внутренняя |
|--------|-----|-----------|
| `whisper-turbo-local-preview` | audio-to-text | ✅ |
| `whisper-medium-local-preview` | audio-to-text | ✅ |

```python
with open("audio.mp3", "rb") as f:
    response = client.audio.transcriptions.create(
        model="whisper-turbo-local-preview",
        file=f
    )
print(response.text)
```

---

## Особенности API

### Thinking-модели (`<think>` теги)

Ряд моделей (например, `deepseek-r1-*`, `qwen3-*` в режиме thinking) оборачивают рассуждения в теги `<think>...</think>` до финального ответа. OpenWebUI отображает это как раскрывающийся блок "Думаю...".

```
<think>
Нужно проанализировать задачу...
</think>
Финальный ответ
```

### Streaming

Используй `stream=True` для получения токенов по мере генерации:

```python
stream = client.chat.completions.create(
    model="Qwen3-235B-A22B-Instruct-2507-FP8",
    messages=[{"role": "user", "content": "Расскажи про LLM"}],
    stream=True
)
for chunk in stream:
    print(chunk.choices[0].delta.content, end="", flush=True)
```

### Скорость и таймауты

- Модели работают по принципу TPS (Tokens Per Second), не гарантированного RPS
- SLA сервиса: 99% (business support), планируется расширение до 99,95%
- При таймауте: увеличь `timeout` на клиенте или используй streaming
- Concurrency: 32–128 запросов на воркер

### 3rd-party интеграции

Переопредели endpoint для OpenAI-совместимых библиотек:

```bash
export OPENAI_API_BASE="https://api.gpt.mws.ru/v1/"
export OPENAI_API_KEY="sk-<ваш_ключ>"
```

Или через класс `OpenAIClient(base_url=..., api_key=...)`.

Поддерживает: LangChain, LlamaIndex, OpenSearch, любые OpenAI-совместимые инструменты.

---

## Получение API-ключа

1. Зарегистрируй продукт на [product.mts.ru](https://product.mts.ru/)
2. Заполни форму: [MWS Tables](https://tabs.mts.ru/share/shrp9ik1zQriP6geyDS3A/fom6GMTAQMFsm1jCPn)
   - `Q1`: ссылка/код продукта из product.mts.ru
   - `Q2`: e-mail для отслеживания (ключ придёт на CРО/РО/Техлида продукта, не на этот адрес)
3. Ключ выдаётся раз в неделю (по понедельникам), автоматически на CРО/РО/Техлида

> **Важно:** API-ключ в формате `sk-...`. Ключи старого формата (ASGK) нужно обменять через `curl http://api.llmops.mts-corp.ru/_asgk_exchange -H "X-ASGK-TOKEN: <asgk>"`

---

## Настройка Firewall (внутренняя сеть MTS)

Внутренний API находится в контуре "Тайна связи". Нужна заявка на [fw.mts.ru](https://fw.mts.ru/):

- **Source:** IP-адрес вашей системы
- **Destination:** `11.61.64.1 – 11.61.64.254` (порты 80, 443)
- Запрашивай всю подсеть `/24` — кластер расширяется и каждый хост является балансировщиком

**Внутренний endpoint:** `https://api.llmops.mts-corp.ru/v1/`  
**Внешний endpoint:** `https://api.gpt.mws.ru/v1/`

---

## FAQ

**Q: Какие модели лучше для ...?**  
A: Качество ответа зависит в первую очередь от промпта. Рекомендуется: составить качественный промпт → сравнить несколько моделей → подобрать параметры (temperature, top_p). Гайд: [promptingguide.ai/ru](https://www.promptingguide.ai/ru)

**Q: Как понять, какая модель внутренняя (данные не уходят)?**  
A: Модели с флагом "Внутренняя" в таблице выше — они запускаются на серверах MTS.

**Q: Почему запрос долго обрабатывается?**  
A: LLM генерируют токены последовательно со скоростью TPS. Используй `stream=True` — пользователь увидит ответ сразу после генерации первых токенов.

**Q: Получаю ошибку сертификата?**  
A: Установи сертификаты с [pki.mts.ru](https://pki.mts.ru/). При использовании Python/requests: `REQUESTS_CA_CERTIFICATES=<путь_до_бандла>`.

**Q: Как использовать RAG?**  
A: Через LangChain (`docs.langchain.com/oss/python/langchain/rag`) или Langflow (`langflow.llmops.mts-corp.ru`).

**Q: Как сделать агента?**  
A: Через LangChain agents или Langflow (`langflow.llmops.mts-corp.ru/agents`).

**Q: Ошибка APITimeoutError?**  
A: Скорость зависит от длины ответа и TPS модели. Ускорить синхронный запрос невозможно — используй streaming.

**Q: Генерация изображений не работает?**  
A: MWS GPT image-gen модели (`qwen-image`, `sd3.5-large-image`, etc.) **не поддерживают** `/v1/images/generations`. Используй `POST /v1/chat/completions` с image-gen моделью — ответ вернёт markdown с изображением.

**Q: Остались вопросы?**  
A: Telegram-чат (только чтение с 20 марта): [t.me/+0UQwJZCR7WozMDYy](https://t.me/+0UQwJZCR7WozMDYy). Канал MTS LINK: [my.mts-link.ru/r/7PReMU](https://my.mts-link.ru/r/7PReMU).

---

## Полезные ссылки

| Ресурс | URL |
|--------|-----|
| Внешний Chat UI | https://ui.gpt.mws.ru/login |
| Внешний API | https://api.gpt.mws.ru/ |
| Внутренний Chat UI | https://ui.llmops.mts-corp.ru/login |
| Внутренний API | https://api.llmops.mts-corp.ru/ |
| No-Code конструктор (Langflow) | https://langflow.llmops.mts-corp.ru/login |
| Grafana мониторинг | https://grafana-gbp.genai.mts-corp.ru/login (reader/reader) |
| OpenAI API spec | https://github.com/openai/openai-openapi |
| Postman коллекция OpenAI | https://www.postman.com/devrel/openai/documentation/k25n3c8/openai-api |
