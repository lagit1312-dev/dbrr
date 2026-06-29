import os
from dotenv import load_dotenv
from logger import logger

load_dotenv()

SCROLL_COUNT = int(os.getenv("SCROLL_COUNT", "10"))
SCROLL_DELAY = int(os.getenv("SCROLL_DELAY", "3"))
MAX_POSTS = int(os.getenv("MAX_POSTS", "50"))
CHROME_PROFILE_PATH = os.getenv("CHROME_PROFILE_PATH", "./chrome_profile")
OUTPUT_DIR = os.getenv("OUTPUT_DIR", "./output")
FB_PAGE_URL = os.getenv("FB_PAGE_URL", "")
FB_KEYWORD = os.getenv("FB_KEYWORD", "")

USE_LLM = os.getenv("USE_LLM", "false").lower() == "true"
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

openai_client = None
if USE_LLM:
    try:
        from openai import OpenAI
        openai_client = OpenAI(
            base_url="http://localhost:9000/v1",
            api_key="your-api-key",
            timeout=10.0,    # Ngắt kết nối ngay nếu không có phản hồi trong 10s
            max_retries=0    # Không cho phép retry tự động để tránh treo tool
        )
        logger.info("🤖 Tiện ích LLM Check: ĐÃ BẬT (Local Proxy - Gemini 3.1 Pro)")
    except ImportError:
        logger.warning("⚠️ Thiếu thư viện openai, LLM check bị vô hiệu hóa.")
else:
    logger.info("ℹ️ Tiện ích LLM Check: tắt (Dùng keyword match cơ bản)")
