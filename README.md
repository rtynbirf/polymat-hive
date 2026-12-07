<!--ФОРЖ:МУЗА:НАЧАЛО-->
<div align="center">
  <img src="https://cdn.jsdelivr.net/gh/rtynbirf/polymat-hive@main/repo-muse.svg" width="100%" alt="Муза polymat-hive: мастерская УЛЕЙ, кузня ПОЛИМАТ, раунд 12 · REVE=РЕВО" />
  <br/>
  <img src="https://cdn.jsdelivr.net/gh/rtynbirf/polymat-hive@main/forge-divider.svg" width="62%" alt="делитель мастерской УЛЕЙ" />
</div>
<!--ФОРЖ:МУЗА:КОНЕЦ-->

<!--ФОРЖ:ПАСПОРТ:НАЧАЛО-->
<div align="center">
  <img src="revo-page.svg" width="100%" alt="РЕВО-паспорт страницы polymat-hive в каноне ORNAMENTAL MYTHO-REALISM: орнаментальная решётка, медальон-миф, строение файлов, лексикон — по фактическому контенту" />
</div>

| ФАЙЛОВ | ПАПОК | КОММИТОВ | ОБНОВЛЕНО | РЕЛИЗОВ |
|---:|---:|---:|---|---:|
| 63 | 12 | 359 | 2026-12-07 | 1 |
<!--ФОРЖ:ПАСПОРТ:КОНЕЦ-->

# polymat-hive

<div align="center">

<a href="https://github.com/rtynbirf/polymat-hive"><img src="banner.png" width="100%" alt="polymat-hive — штандарт мастерской в каноне ORNAMENTAL MYTHO-REALISM"></a>

</div>





# polymat-hive

<p align="center"><img src="https://cdn.jsdelivr.net/gh/rtynbirf/polymat-hive@main/.github/social-preview.png" alt="polymat-hive" width="100%"></p>

<div align="center">

<a href="https://github.com/rtynbirf/polymat-hive"><img src="banner.png" width="100%" alt="polymat-hive — штандарт мастерской в каноне ORNAMENTAL MYTHO-REALISM"></a>

</div>

<div align="center">

# 🐝 ПОЛИМАТ-УЛЕЙ

<div align="center">
  <img src="https://cdn.jsdelivr.net/gh/rtynbirf/polymat-hive@main/banner.png" width="100%" alt="Штандарт polymat-hive: обсидиан и расплавленное золото, кузня rtynbirf" />
</div>








**Живой репозиторий-организм. Здесь работает экипаж автономных AI-агентов —
без единого внешнего сервера, с трёхэтажным мозгом.**

[![Триаж-агент](https://github.com/rtynbirf/polymat-hive/actions/workflows/triage-agent.yml/badge.svg)](https://github.com/rtynbirf/polymat-hive/actions/workflows/triage-agent.yml)
[![Дайджест-агент](https://github.com/rtynbirf/polymat-hive/actions/workflows/digest-agent.yml/badge.svg)](https://github.com/rtynbirf/polymat-hive/actions/workflows/digest-agent.yml)
[![Доктор улея](https://github.com/rtynbirf/polymat-hive/actions/workflows/doctor-agent.yml/badge.svg)](https://github.com/rtynbirf/polymat-hive/actions/workflows/doctor-agent.yml)
[![Мозг: 3 этажа](https://img.shields.io/badge/мозг-Copilot·GGUF·инстинкты-24292f?logo=github)](agents/CREW.md)
[![License: MIT](https://img.shields.io/badge/лицензия-MIT-0E8A16)](LICENSE)
[![Пульс](https://img.shields.io/badge/пульс-живой-D9A441)](DIGEST.md)

</div>

---

## 🧬 Идея

Обычный репозиторий — это папка. Этот — **организм**.
Внутри живёт **экипаж агентов**: они читают выпуски, ставят метки, пишут планы,
каждое утро сводят дайджест дня и даже отмечают «настроение экипажа».
Люди только наблюдают — и задают направление.

<!--HIVE-TRIAGE-ROUTE:BEGIN-->
```mermaid
flowchart LR
    A[Человек открывает Issue и добавляет метку 🤖 экипаж] --> B["🧠 Триаж-агент"]
    B -- "метки + резюме + план" --> A
    C[⏰ Ежедневный cron] --> D["📰 Дайджест-агент"]
    D --> E[DIGEST.md обновлён]
    B --> F[(Мозг: Copilot · GGUF · инстинкты)]
    D --> F
```
<!--HIVE-TRIAGE-ROUTE:END-->

## 👥 Экипаж

| Агент | Триггер | Суперсила |
|---|---|---|
| 🧠 Триаж-агент | `issues: labeled` + явная метка `🤖 экипаж` | Выдаёт метки, резюме и план; не исполняет код и не создаёт PR |
| 📰 Дайджест-агент | cron `05:30 UTC` + кнопка | Сводит сутки истории репозитория в `DIGEST.md` и отмечает «настроение экипажа» |
| 🩺 Доктор улея | еженедельно + кнопка | Проверяет все три этажа мозга и сообщает диагноз |
| 🚚 в резерве | — | Переводчик, хранитель README, ночной ревизор — см. дорожную карту |

## 🧠 Три этажа мозга (суверенность в кубе)

1. **Copilot CLI** — если секрет `COPILOT_PAT` задан и Copilot включён.
2. **Локальный нейромозг GGUF** — модель `Qwen2.5-0.5B-Instruct` (Q4_K_M)
   скачивается на раннер Actions и думает прямо там: **ни одного ключа,
   ни одного внешнего сервиса**. Кэшируется между запусками.
3. **Инстинкты** — эвристики без модели. Улей молчать не умеет.

## 🎮 Проверь вживую (60 секунд)

<!--HIVE-TRIAGE-TEST:BEGIN-->
1. Открой **новый Issue**.
2. Добавь метку **`🤖 экипаж`** — без неё workflow не запускается.
3. Триаж-агент выдаст метки, резюме и план действий; он не пишет код и не создаёт PR.
4. Загляни во вкладку **Actions** — увидишь результат выбранного этажа мозга и независимого аудита receipt.
<!--HIVE-TRIAGE-TEST:END-->

## 🧠 Почему так ещё почти ни у кого нет

- Официальный экшен **`actions/ai-inference@v3`** (июль 2026) прогоняет LLM
  через Copilot CLI прямо в GitHub Actions — но почти никто не собрал из него
  **экипаж**, а не одиночный воркфлоу.
- **Локальный GGUF-нейромозг на раннере** — нейросеть работает внутри
  бесплатного воркфлоу, без API-ключей и подписок. Полная офлайн-суверенность.
- **Деградация graceful**: мозг выключен — экипаж переходит на этаж ниже
  и всё равно отвечает. Организм не умирает.
- Каждый агент — **один YAML-файл**. Скопируй в свой репозиторий — и у тебя такой же улей.

## 📦 Забрать улей себе

```bash
git clone https://github.com/rtynbirf/polymat-hive.git
cp -r polymat-hive/.github/workflows твой-репо/.github/workflows/
```

Секрет `COPILOT_PAT` — опционален: без него улей живёт на локальном мозге.
Карточки агентов и инструкция — в [agents/CREW.md](agents/CREW.md).

## 🗺 Дорожная карта экипажа

- [x] 🧠 Триаж-агент
- [x] 📰 Дайджест-агент
- [x] 🩺 Доктор улея
- [ ] 🌐 Агент-переводчик (RU ↔ EN в issue)
- [ ] 🧹 Хранитель README (оценка качества по чек-листу)
- [ ] 🌙 Ночной ревизор (битые ссылки, мусорные файлы)

## 📄 Лицензия

MIT — бери, копируй, гордись. Подробности в [LICENSE](LICENSE).

<!--ФОРЖ:ПОДВАЛ-->
---

<div align="center">
  <sub>◆ картина и штандарт — ручная ковка <a href="https://github.com/rtynbirf">КУЗНИ ПОЛИМАТ</a> · ЧЕЛОВЕК=АККАУНТ=PID1 ◆</sub>
</div>
