"""
Script đơn giản: Prompt viết sẵn trong code → Gọi Ollama → Lưu câu trả lời vào file .txt
Chỉ cần nhập tên file khi chạy.
"""

import os
import sys
from datetime import datetime
from pathlib import Path

import ollama
from dotenv import load_dotenv


# ===== CẤU HÌNH UTF-8 STDOUT & LOAD BIẾN MÔI TRƯỜNG TỪ .env =====
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

load_dotenv(Path(__file__).resolve().parent / ".env")

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
MODEL_NAME = os.getenv("MODEL_NAME", "llama3.1:8b")
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", "./outputs"))


# ===== PROMPT VIẾT SẴN Ở ĐÂY =====
# Sửa nội dung trong dấu """ ... """ để đổi prompt
PROMPT = """
Tôi làm việc 2 năm, bị công ty sa thải không báo trước 30 ngày. Tôi có được bồi thường không?
Bạn là trợ lý pháp lý Việt Nam chuyên về Luật Lao động.
Nhiệm vụ: Phân tích tình huống người dùng dựa trên các điều luật được cung cấp.
Hãy phân tích theo cấu trúc IRAC và trích dẫn điều luật cụ thể.

""".strip()


def setup():
    """Tạo thư mục output nếu chưa có"""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def get_filename_from_user() -> str:
    """Nhập tên file từ người dùng"""
    print("\n" + "=" * 60)
    print("ĐẶT TÊN FILE KẾT QUẢ")
    print("=" * 60)
    print("(Không cần gõ đuôi .txt, script tự thêm)")
    print("-" * 60)

    filename = input("Tên file: ").strip()

    if not filename:
        filename = f"answer_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        print(f"→ Không nhập, dùng tên mặc định: {filename}")

    return filename


def ask_ollama(prompt: str, model: str = MODEL_NAME) -> str:
    """Gửi prompt đến Ollama, trả về câu trả lời"""
    client = ollama.Client(host=OLLAMA_HOST)

    print(f"\n⏳ Đang gọi model '{model}'...")
    print("(Quá trình này có thể mất vài giây đến vài phút)\n")

    response = client.chat(
        model=model,
        messages=[{"role": "user", "content": prompt}]
    )

    return response["message"]["content"]


def save_to_file(prompt: str, answer: str, filename: str) -> Path:
    """Lưu prompt + câu trả lời vào file .txt"""
    if not filename.endswith(".txt"):
        filename += ".txt"

    filepath = OUTPUT_DIR / filename

    # Nếu file đã tồn tại → thêm timestamp
    if filepath.exists():
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        stem = filepath.stem
        filepath = OUTPUT_DIR / f"{stem}_{timestamp}.txt"
        print(f"⚠️  File đã tồn tại. Lưu thành: {filepath.name}")

    content = f"""{"=" * 60}
PROMPT
{"=" * 60}
{prompt}

{"=" * 60}
CÂU TRẢ LỜI
{"=" * 60}
{answer}

{"=" * 60}
Metadata
{"=" * 60}
Model: {MODEL_NAME}
Thời gian: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
Ollama host: {OLLAMA_HOST}
"""

    filepath.write_text(content, encoding="utf-8")
    return filepath


def main():
    print("\n" + "🤖 " * 20)
    print("   OLLAMA PROMPT → TXT")
    print("🤖 " * 20)

    setup()

    print(f"\n📝 Prompt hiện tại ({len(PROMPT)} ký tự):")
    print("-" * 60)
    preview = PROMPT if len(PROMPT) <= 300 else PROMPT[:300] + "..."
    print(preview)
    print("-" * 60)

    # Bước 1: Nhập tên file
    filename = get_filename_from_user()

    # Bước 2: Gọi Ollama
    try:
        answer = ask_ollama(PROMPT)
    except Exception as e:
        print(f"\n❌ Lỗi khi gọi Ollama: {e}")
        print("\n💡 Kiểm tra:")
        print("   - Container Ollama đang chạy chưa? (docker ps)")
        print(f"   - Host có đúng không? ({OLLAMA_HOST})")
        print(f"   - Model '{MODEL_NAME}' đã pull chưa?")
        sys.exit(1)

    # In preview câu trả lời
    print("\n" + "=" * 60)
    print("CÂU TRẢ LỜI")
    print("=" * 60)
    preview = answer if len(answer) <= 1000 else answer[:1000] + "\n... (còn nữa)"
    print(preview)
    print("=" * 60)
    print(f"📊 Tổng độ dài: {len(answer)} ký tự")

    # Bước 3: Lưu file
    filepath = save_to_file(PROMPT, answer, filename)
    print(f"\n✅ Đã lưu vào: {filepath.absolute()}")
    print(f"📁 Thư mục: {OUTPUT_DIR.absolute()}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Đã hủy bởi người dùng.")
        sys.exit(0)