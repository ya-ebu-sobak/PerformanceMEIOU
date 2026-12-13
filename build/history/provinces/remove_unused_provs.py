import re, os, sys

SKIP_NAMES = {"error.log"}
SKIP_EXTS  = {".py", ".log"}

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_PATH   = os.path.join(SCRIPT_DIR, "error.log")

# Мягкий regex — ловит строку независимо от номера map.cpp и регистра
LINE_RE    = re.compile(r"Province\s+(\d{1,4})\s+has no pixels", re.IGNORECASE)
# Ведущие цифры в имени файла
FILE_ID_RE = re.compile(r"^(\d+)")


def pause():
    try: input("\nНажмите Enter для выхода...")
    except Exception: pass


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    print("Папка:", SCRIPT_DIR)

    if not os.path.isfile(LOG_PATH):
        print("!! error.log не найден рядом со скриптом")
        return

    # 1. ID из лога
    ids = set()
    with open(LOG_PATH, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            m = LINE_RE.search(line)
            if m:
                ids.add(int(m.group(1)))

    print(f"ID из лога ({len(ids)}): {sorted(ids)}")
    if not ids:
        print("В логе не найдено ни одного ID — нечего искать.")
        return

    # 2. Удаляем подходящие файлы
    deleted = 0
    failed  = 0
    for name in sorted(os.listdir(SCRIPT_DIR)):
        path = os.path.join(SCRIPT_DIR, name)
        if not os.path.isfile(path):
            continue
        if name in SKIP_NAMES:
            continue
        if os.path.splitext(name)[1].lower() in SKIP_EXTS:
            continue

        m = FILE_ID_RE.match(name)
        if not m:
            continue

        if int(m.group(1)) not in ids:
            continue

        try:
            os.remove(path)
            print("УДАЛЁН:", name)
            deleted += 1
        except Exception as e:
            print("!! НЕ УДАЛОСЬ:", name, "->", e)
            failed += 1

    print(f"\nИтого удалено: {deleted}, ошибок: {failed}")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback; traceback.print_exc()
    finally:
        pause()