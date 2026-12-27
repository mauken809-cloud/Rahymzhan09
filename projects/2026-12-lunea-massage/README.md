# Lunea Massage (Семей) — Reels
- **Задача:** премиальный ролик 20–25 с, цель — записи в Direct (@lunea_massage_semey).
- **Состояние:** v2 (`Дайын/lunea_v2.mp4`) отправлена 2026-12-27: голос Serena из v1 попросили заменить, теперь Sohee (`golos_sohee/`). Ждёт оценки. Клиент торопился, поэтому без отдельной раскадровки.
- **Исходники:** `Бастапқы/lunea-ogon.mov`, `Бастапқы/lunea-kabinet.mov` (низкое разрешение).
- **Голос:** Qwen3-TTS 0.6B CustomVoice, Serena (Apache 2.0), файлы в `golos/`. Музыка синтезирована в `zvuk.py`. Шрифт Cormorant Garamond (OFL).
- **Собрать:** `python3 zvuk.py golos ЗВУК.wav`, затем `python3 rolik.py render ВЫХОД.mp4 ЗВУК.wav`.
