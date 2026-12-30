# Инструменты генерации сериала и видео — что подключено здесь

Проверка выполнена в этой папке. Повторная установка/докачка: `powershell -ExecutionPolicy Bypass -File .\setup_video_tools.ps1`

## Работает локально (проверено)

| Этап | Инструмент | Как запустить |
|---|---|---|
| Сценарий | LLM (агент) + `koreyskaya-dorama-7-minut.md` | текст правится в `.md` |
| Слайды сцен | Pillow (`make_video.py`) | `python make_video.py` → `video_assets\slides\` (32 шт.), `music_theme.wav` |
| Озвучка RU (оффлайн) | Windows TTS «Microsoft Irina Desktop» (`tts.ps1`) | `powershell -ExecutionPolicy Bypass -File .\tts.ps1` → `video_assets\tts\` (32 wav) |
| Музыка | синтез numpy в `make_video.py` (пады + пентатоника) | пересоздаётся автоматически |
| Монтаж/кодировка | FFmpeg из `imageio-ffmpeg` (`encode_video.py`) | `python encode_video.py 1..10` → `video\episodeXX.mp4` (7:00 каждая) |
| Склейка всех серий | `concat_video.py` | `video\7_minut_do_luny_ALL_70min.mp4` (1:10:00) |
| Вертикаль TikTok 9:16 | `make_tiktok.py` (блюр-фон, 1080×1920, 30 fps) | `python make_tiktok.py` → `tiktok\episodeXX_tiktok_1080x1920.mp4` |
| Озвучка RU (нейро) | пакет `edge-tts` установлен (голоса `ru-RU-SvetlanaNeural`, `ru-RU-DmitryNeural`) | ⚠️ сервис Microsoft с этой сети закрывает соединение (проверено 2 голосами) — использовать после смены сети/VPN; до тех пор работает Irina |
| Шрифты | Arial/Arial Bold (кириллица), Malgun Gothic (корейский) | уже в Windows |

## НЕ подключено здесь (проверено поиском инструментов)

- **Облачное AI-видео с актёрами (HeyGen, Veo, Replicate и т.п.)** — в каталоге инструментов этого окружения их нет, MCP-ресурсы пусты (`list_mcp_resources` → пусто), а видеомоделей у провайдера 0 (`models type=video` → 0). Скиллы HeyGen/Veo в списке есть как файлы-инструкции под внешний Composio/Rube MCP, но сам сервер сюда не подключён.
- Чтобы включить облако: нужен подключённый Composio/Rube MCP **или** API-ключи пользователя (HeyGen/Replicate/ElevenLabs/Veo). Дайте ключи/доступ — тогда пайплайн расширится: промпт сцены → AI-ролик → склейка тем же FFmpeg.

## Итоговый пайплайн сейчас

`сценарий (.md)` → `make_video.py` (слайды+музыка) → `tts.ps1` (Irina) → `encode_video.py` (серии 7:00) → `make_tiktok.py` (9:16 для TikTok) → загрузка в TikTok по одной серии.
