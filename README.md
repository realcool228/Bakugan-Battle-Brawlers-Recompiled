# Bakugan Battle Brawlers Recompiled

**[Download for Windows x64 · Скачать для Windows x64](https://github.com/realcool228/Bakugan-Battle-Brawlers-Recompiled/releases/download/v0.1.0/BB-Arena-v0.1.0-win64.zip)** · [All releases / Все версии](https://github.com/realcool228/Bakugan-Battle-Brawlers-Recompiled/releases)

Unofficial bilingual launcher for [BB Recomp](https://github.com/RealAmethyst/BakuganBB-recomp). No game files or saved games are included. This project is independent of the publishers and upstream developers.

## Quick start

1. Download **BB-Arena-v0.1.0-win64.zip** under Releases. Extract it into a writable folder. Keep all files together. Use a Vulkan-capable GPU with current drivers and the Microsoft Visual C++ x64 runtime.
2. Open **BB-Launcher.exe**. English is the default. Choose **Русский** under **Language / Язык** to change the launcher UI. This does not translate game dialogue.
3. Choose **Play** or press **F5**. Select your own supported extracted Xbox 360 game folder containing **default.xex** and **media**. ISO files cannot be selected directly.
4. First launch installs [BB Recomp v0.1.0-alpha.1](https://github.com/RealAmethyst/BakuganBB-recomp/releases/tag/v0.1.0-alpha.1) from GitHub and applies the supplied Vulkan module. For offline installation put the original bb-recomp-0.1.0-alpha.1-windows-x64.zip beside the launcher. Both paths check SHA-256 against setup_runtime.py.

Start with 30 FPS. The Vulkan alpha-test option on the Textures tab targets arena artifacts. Restart the game to compare results. Some graphics issues may remain. Optional windowed filters and 60 FPS interpolation require Python 3.10 x64 and **Install-Effects.cmd**, which downloads dependencies into a local virtual environment. Interpolation does not change simulation speed or guarantee 60 unique game frames.

## Local data

Settings and game paths stay under %LOCALAPPDATA%\BB-Arena. Saves are under bb-recomp-0.1.0-alpha.1-windows-x64\user-data there. Voice switching and intro skipping may create local links or copies under VoiceData and need extra disk space. Do not share that directory or your game folder. Share only the clean release ZIP.

## Установка на русском

1. Скачай **BB-Arena-v0.1.0-win64.zip** по ссылке выше. Распакуй весь архив в отдельную папку с правом записи. Для игры нужны Windows x64, видеокарта с Vulkan, актуальный драйвер и Microsoft Visual C++ x64 Runtime.
2. Запусти **BB-Launcher.exe** и выбери **Language / Язык → Русский**. Переведены настройки лаунчера. Язык диалогов в игре остаётся прежним.
3. Оставь **30 FPS** и нажми **Играть** или **F5**. При первом запуске лаунчер загрузит [BB Recomp](https://github.com/RealAmethyst/BakuganBB-recomp/releases/tag/v0.1.0-alpha.1) и проверит SHA-256. Для установки без сети положи оригинальный архив bb-recomp-0.1.0-alpha.1-windows-x64.zip рядом с EXE.
4. Укажи папку своей распакованной версии игры Xbox 360 с **default.xex** и **media**. Выбор ISO напрямую не поддерживается. Игра и чужие сохранения в комплект не входят.
5. Сохранения появятся в %LOCALAPPDATA%\BB-Arena\bb-recomp-0.1.0-alpha.1-windows-x64\user-data. При пропуске заставок или смене озвучки могут понадобиться дополнительные гигабайты на системном диске.

Для обычного запуска Python не нужен. Для оконных фильтров и интерполяции до 60 FPS установи Python 3.10 x64 и запусти **Install-Effects.cmd** при подключённом интернете. Интерполяция добавляет промежуточные кадры. Скорость игровой логики остаётся прежней.

## Graphics / Графика

Default settings match the tested local profile. The first launch uses 1× resolution, 30 FPS, Textures · Vulkan FBO, full GPU readback, synchronous shader writes, 4× anisotropic filtering and a 768/1536 MB texture cache. The arena alpha-test fix is enabled. If artifacts persist, compare the same scene with the fix disabled after restarting and report the GPU, driver and arena.

По умолчанию выставлены 1×, 30 FPS, «Текстуры · Vulkan FBO», полное чтение с GPU, синхронная запись из шейдеров, фильтрация 4× и кэш 768/1536 МБ. Исправление полос на арене включено. Если полосы остаются, сравни ту же сцену после отключения исправления на вкладке «Текстуры» и перезапуска игры. В сообщении об ошибке укажи видеокарту, версию драйвера и арену.

## Build and credits

Use Windows x64, Python 3.10 with Tk and PyInstaller 6.16.0. Run in this directory and copy dist/BB-Launcher.exe beside the scripts.

```powershell
python -m PyInstaller --noconfirm --onefile --windowed --name BB-Launcher --icon NONE --hidden-import ctypes.wintypes --hidden-import msvcrt --hidden-import argparse --hidden-import unicodedata launcher.py
```

The included rexgpu-xenos.dll uses ReXGlue revision c94f5ebdcb3c9d1a460ca48e04f9758448f8d518 with upstream BB Recomp changes and bakugan-alpha.patch. The command above builds only the launcher. See UPSTREAM-LICENSE and licenses for third-party terms and credits.

## Gameplay / Игра

Screenshots from local test builds. Visual quality varies by arena and GPU.  
Кадры из локальных тестовых сборок. Качество изображения зависит от арены и видеокарты.

![Tutorial / Обучение](https://raw.githubusercontent.com/realcool228/Bakugan-Battle-Brawlers-Recompiled/v0.1.0/screenshots/tutorial.png)

![Battle / Бой](https://raw.githubusercontent.com/realcool228/Bakugan-Battle-Brawlers-Recompiled/v0.1.0/screenshots/battle.png)
