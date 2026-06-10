"""cookies.txt ni .env uchun base64 ga aylantirish."""
import base64
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "cookies.txt"
    if not src.is_file():
        print(f"Fayl topilmadi: {src}")
        print("Ishlatish: python scripts/encode_cookies.py cookies.txt")
        sys.exit(1)

    data = base64.b64encode(src.read_bytes()).decode("ascii")
    print("Quyidagini .env yoki Render Environment ga qo'shing:\n")
    print(f"COOKIES_BASE64={data}")
    print("\nYoki qisqa variant (Render dashboard Secret):")
    print(data[:80] + "...")


if __name__ == "__main__":
    main()
