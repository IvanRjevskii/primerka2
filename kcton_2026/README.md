# КЦтон_2026 — Демографический аналитический портал

Веб-приложение для мониторинга, анализа и прогнозирования численности населения муниципальных образований РФ.

## Структура проекта

```
kcton_2026/
├── backend/              # FastAPI бэкенд
│   ├── app/
│   │   ├── api/         # API endpoints
│   │   ├── core/        # Конфигурация
│   │   ├── models/      # SQLAlchemy модели
│   │   ├── services/    # Бизнес-логика, ML
│   │   └── utils/       # Утилиты, ETL
│   └── data/            # CSV файлы (не коммитить в git)
├── frontend/            # React фронтенд
│   ├── src/
│   │   ├── components/  # UI компоненты
│   │   ├── pages/       # Страницы
│   │   ├── hooks/       # Custom hooks
│   │   └── styles/      # Стили
│   └── public/
└── README.md
```

## Быстрый старт

### Бэкенд

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows

pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Фронтенд

```bash
cd frontend
npm install
npm run dev
```

## Загрузка данных

Поместите CSV файлы Росстата в `backend/data/`:
- population_regions_clean.csv
- population_master.csv
- И другие файлы согласно спецификации

Затем выполните:
```bash
python -m app.utils.etl_loader
```

## API Документация

После запуска бэкенда доступна по адресу: http://localhost:8000/docs
