"""Modül 2 için komut satırı menüsü.

Tek başına çalıştırma:   python -m tools.encryption_menu
main.py içinde:          from tools.encryption_menu import encryption_menu
                         encryption_menu(builder)   # builder: ReportBuilder
"""
from pathlib import Path

from core.base import Result, Severity
from tools.encryption_tool import SUFFIX, EncryptionTool

ICONS = {Severity.OK: "[+]", Severity.WARNING: "[!]", Severity.CRITICAL: "[X]"}


def _ask_path(prompt: str) -> str:
    # Windows'ta dosyayı sürükleyince yol tırnak içinde gelir; temizle.
    return input(prompt).strip().strip('"').strip("'")


def _ask_yes_no(prompt: str) -> bool:
    return input(f"{prompt} (e/h): ").strip().lower() in ("e", "evet", "y")


def _print_result(result: Result) -> None:
    print(f"\n--- {result.tool_name}: {result.status.value} ---")
    for f in result.findings:
        print(f" {ICONS[f.severity]} {f.title}: {f.detail}")
    print()


def _target(path: Path, mode: str) -> Path:
    """Işlem sonunda oluşacak dosyanın yolu (üzerine yazma sorusu için)."""
    if mode == "sifrele":
        return path.with_name(path.name + SUFFIX)
    if path.suffix == SUFFIX:
        return path.with_suffix("")
    return path.with_name(path.name + ".decrypted")


def _do(tool: EncryptionTool, mode: str, builder) -> None:
    path = _ask_path("Dosya yolu: ")
    if not path:
        print("Yol girilmedi.\n")
        return
    if mode == "coz" and not path.endswith(SUFFIX):
        print(f"Not: dosya {SUFFIX} ile bitmiyor, yine de denenecek.")

    overwrite = False
    out = _target(Path(path), mode)
    if Path(path).is_file() and out.exists():
        if not _ask_yes_no(f"{out.name} zaten var, üzerine yazılsın mı?"):
            print("İptal edildi.\n")
            return
        overwrite = True

    tool.run(mode, path, overwrite=overwrite)  # parola getpass ile sorulur
    result = tool.report()
    _print_result(result)
    if builder is not None:
        builder.add(result)


def encryption_menu(builder=None) -> None:
    tool = EncryptionTool()
    while True:
        print("=== Dosya Şifreleme (AES-256-GCM) ===")
        print("1) Dosya şifrele")
        print("2) Şifreli dosyayı çöz")
        print("0) Geri")
        choice = input("Seçim: ").strip()
        if choice == "1":
            _do(tool, "sifrele", builder)
        elif choice == "2":
            _do(tool, "coz", builder)
        elif choice == "0":
            return
        else:
            print("Geçersiz seçim.\n")


if __name__ == "__main__":
    try:
        encryption_menu()
    except (KeyboardInterrupt, EOFError):
        print("\nÇıkıldı.")
