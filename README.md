# Bakugan Battle Brawlers Recompiled

**[Download v0.2.1 for Windows x64 · Скачать для Windows x64](https://github.com/realcool228/Bakugan-Battle-Brawlers-Recompiled/releases/download/v0.2.1/BB-Arena-v0.2.1-win64.zip)** · [Release notes / Что нового](https://github.com/realcool228/Bakugan-Battle-Brawlers-Recompiled/releases/tag/v0.2.1)

An unofficial Windows launcher for *Bakugan Battle Brawlers* (Xbox 360, 2009), built on [BB Recomp](https://github.com/RealAmethyst/BakuganBB-recomp) and the [ReXGlue](https://github.com/rexglue/rexglue-sdk) static recompilation SDK. Import a compatible ISO offline, adjust Vulkan graphics and choose keyboard or controller input. The launcher supports English and Russian. Bring your own game files.

Неофициальный лаунчер для Windows на базе BB Recomp и ReXGlue. Поддерживает автономный импорт совместимого ISO, настройку графики Vulkan, клавиатуру и геймпады. Интерфейс доступен на русском и английском языках. Для запуска нужна собственная копия игры.

**[realcool228](https://github.com/realcool228)** developed the launcher and integration with assistance from **OpenAI Codex**.

Автор лаунчера и интеграции — **realcool228**. В разработке, тестировании и подготовке документации использовался **OpenAI Codex**.

## Quick start

1. Use **BB-Arena-v0.2.1-win64.zip**. Extract it into a writable folder. Keep all files together. Use a Vulkan-capable GPU with current drivers and the Microsoft Visual C++ x64 runtime.
2. Open **BB-Launcher.exe**. English is the default. Choose **Русский** under **Language / Язык** to change the launcher UI. This does not translate game dialogue.
3. Click **ISO…** and select your Xbox 360 .iso, or use **Game folder** for extracted default.xex and media. Press **Play** or **F5**. The first import takes about 3.1 GiB on the system drive. Keep the ISO at the same path for subsequent launches or select the extracted directory under %LOCALAPPDATA%\BB-Arena\Images.
4. The Windows EXE includes BB Recomp 0.1.0-alpha.1 and the patched Vulkan module. No network connection is required for standard play. The included host was precompiled for one executable revision. Other dumps work only if they have a readable XDVDFS partition, matching default.xex and compatible assets. No game data is provided.

Start with 30 FPS. The Vulkan alpha-test option on the Textures tab targets arena artifacts. Restart the game to compare results. Some graphics issues may remain. Optional windowed filters and 60 FPS interpolation require Python 3.10 x64 and **Install-Effects.cmd**, which downloads dependencies into a local virtual environment. Interpolation does not change simulation speed or guarantee 60 unique game frames.

## Local data

Settings and game paths stay under %LOCALAPPDATA%\BB-Arena. Saves are under bb-recomp-0.1.0-alpha.1-windows-x64\user-data there. Voice switching and intro skipping may create local links or copies under VoiceData and need extra disk space. Do not share that directory or your game folder. Share only the clean release ZIP.

## Установка на русском

1. Скачай **BB-Arena-v0.2.1-win64.zip**. Распакуй весь архив в отдельную папку с правом записи. Для игры нужны Windows x64, видеокарта с Vulkan, актуальный драйвер и Microsoft Visual C++ x64 Runtime.
2. Запусти **BB-Launcher.exe** и выбери **Language / Язык → Русский**. Переведены настройки лаунчера. Язык диалогов в игре остаётся прежним.
3. Нажми **ISO…** и выбери свой образ Xbox 360. Для распакованной игры нажми **Папка игры** и укажи каталог с default.xex и media. Нажми **Играть** или **F5**.
4. Первый импорт занимает около 3,1 ГиБ на системном диске. Повторный запуск использует кэш. Если образ перенесён, можно выбрать распакованную папку в %LOCALAPPDATA%\BB-Arena\Images. Готовая сборка BB Recomp и патч Vulkan встроены в EXE. Для обычной игры интернет не нужен. Поддерживаются образы XDVDFS с совместимыми ресурсами и той же версией default.xex. Игра в комплект не входит.
5. Сохранения появятся в %LOCALAPPDATA%\BB-Arena\bb-recomp-0.1.0-alpha.1-windows-x64\user-data. При пропуске заставок или смене озвучки могут понадобиться дополнительные гигабайты на системном диске.

Для обычного запуска Python не нужен. Для оконных фильтров и интерполяции до 60 FPS установи Python 3.10 x64 и запусти **Install-Effects.cmd** при подключённом интернете. Интерполяция добавляет промежуточные кадры. Скорость игровой логики остаётся прежней.

## Graphics / Графика

Default settings match the tested local profile. The first launch uses 1× resolution, 30 FPS, Textures · Vulkan FBO, full GPU readback, synchronous shader writes, 4× anisotropic filtering and a 768/1536 MB texture cache. The arena alpha-test fix is enabled. If artifacts persist, compare the same scene with the fix disabled after restarting and report the GPU, driver and arena.

По умолчанию выставлены 1×, 30 FPS, «Текстуры · Vulkan FBO», полное чтение с GPU, синхронная запись из шейдеров, фильтрация 4× и кэш 768/1536 МБ. Исправление полос на арене включено. Если полосы остаются, сравни ту же сцену после отключения исправления на вкладке «Текстуры» и перезапуска игры. В сообщении об ошибке укажи видеокарту, версию драйвера и арену.

## Build and credits

**Project author / Автор проекта** — [realcool228](https://github.com/realcool228) · BB Arena launcher and integration / лаунчер BB Arena и интеграция.

- [RealAmethyst and the BB Recomp contributors](https://github.com/RealAmethyst/BakuganBB-recomp) — Bakugan PC host and upstream patches / основа ПК-версии.
- [Tom Clay and the ReXGlue contributors](https://github.com/rexglue/rexglue-sdk) — static recompilation SDK and runtime / SDK статической рекомпиляции и среда исполнения.
- [Ben Vanik and Xenia contributors](https://github.com/xenia-project/xenia) — underlying emulation technology.
- This unofficial launcher adds ISO import, bilingual settings and a Vulkan alpha-test adjustment. It does not recompile arbitrary executables at runtime.

Download the [upstream Windows ZIP](https://github.com/RealAmethyst/BakuganBB-recomp/releases/download/v0.1.0-alpha.1/bb-recomp-0.1.0-alpha.1-windows-x64.zip) as bb.zip and verify its SHA-256 against setup_runtime.py before building. Use Windows x64, Python 3.10 with Tk and PyInstaller 6.16.0. Run in this directory and copy dist/BB-Launcher.exe beside the scripts.

```powershell
python -m PyInstaller --noconfirm --onefile --windowed --name BB-Launcher --icon Bakugan.ico --add-data "Bakugan.ico;." --hidden-import ctypes.wintypes --hidden-import msvcrt --hidden-import argparse --hidden-import unicodedata --add-data "bb.zip;." --add-data "rexgpu-xenos.dll;." launcher.py
```

The included rexgpu-xenos.dll uses ReXGlue revision c94f5ebdcb3c9d1a460ca48e04f9758448f8d518 with upstream BB Recomp changes and bakugan-alpha.patch. The command above builds only the launcher. See UPSTREAM-LICENSE and licenses for third-party terms and credits.

## Gameplay / Игра

Screenshots from local test builds. Visual quality varies by arena and GPU.  
Кадры из локальных тестовых сборок. Качество изображения зависит от арены и видеокарты.

![Tutorial / Обучение](https://raw.githubusercontent.com/realcool228/Bakugan-Battle-Brawlers-Recompiled/v0.2.1/screenshots/tutorial.png)

![Battle / Бой](https://raw.githubusercontent.com/realcool228/Bakugan-Battle-Brawlers-Recompiled/v0.2.1/screenshots/battle.png)
