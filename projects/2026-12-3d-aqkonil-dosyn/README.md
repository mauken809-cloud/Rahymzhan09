# 3D-анимация «Ақкөңіл Досын киім алғанда» (Семей)
- **Задача:** перевести готовый скетч в 3D-мультфильм с тем же сюжетом, движениями и звуком.
- **Состояние:** v1 отправлена 2026-12-29, ждёт оценки. Без раскадровки: просили автономно и сразу готовый ролик.
- **Файлы:** исходник `Бастапқы/aqkonil-dosyn.mp4`, ролик `Дайын/3d_aqkonil-dosyn_v1.mp4`, обложка `Дайын/3d_aqkonil-dosyn_oblozhka.jpg`.
- **Как сделано:** старая надпись убрана LaMa → опорные кадры (каждый 5-й, в быстрых местах чаще) через Stable Diffusion 1.5 (3danimationdiffusion + LCM + ControlNet tile и lineart, strength 0.55, 3 шага) → цвет и вывески возвращены из исходника → Real-ESRGAN до 1080×1920 → промежуточные кадры по оптическому потоку → переходы 8 кадров, свет, новая надпись, исходный звук.
- **Модели (Hugging Face / GitHub):** stablediffusionapi/3danimationdiffusion, latent-consistency/lcm-lora-sdv1-5, lllyasviel/control_v11f1e_sd15_tile, control_v11p_sd15_lineart, Carve/LaMa-ONNX, realesr-general-x4v3. torch ставить с PyPI.
- **Собрать:** `scripts/` (пути `S` поправить на рабочую папку; кадры исходника в `src/`): `lama.py all` → `keys.py run 5` → `hard.py` → `build.sh`. Около 2 часов без видеокарты.
- **Знать:** в исходнике в конце чужой мем с TikTok (@marcelocosfer), знак автора оставлен. Для рекламы лучше вырезать.
