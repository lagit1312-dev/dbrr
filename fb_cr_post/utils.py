import os
import re
import json
from datetime import datetime
from pathlib import Path
from logger import logger
def normalize_text(text):
    """Chuẩn hóa text: bỏ khoảng trắng thừa, xuống dòng, ký tự đặc biệt"""
    text = re.sub(r'\s+', ' ', text)  # Gộp nhiều khoảng trắng/xuống dòng thành 1
    text = text.strip()
    return text

def save_results(results, keyword, page_url, output_dir):
    """Lưu kết quả ra file JSON"""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_kw = re.sub(r'[^\w]', '_', keyword)[:30].strip('_')

    filepath = os.path.join(output_dir, f"fb_{safe_kw}_{timestamp}.json")

    output_data = {
        "keyword": keyword,
        "page_url": page_url,
        "crawl_time": datetime.now().isoformat(),
        "total_matched": len(results),
        "posts": [],
    }

    for i, post in enumerate(results):
        output_data["posts"].append({
            "stt": i + 1,
            "author": post.get("author", ""),
            "content": post["content"],
            "post_url": post.get("postUrl", ""),
            "reactions": post.get("reactions", ""),
            "comments": post.get("comments", ""),
            "shares": post.get("shares", ""),
            "image_count": post.get("imageCount", 0),
        })

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)

    logger.info(f"\n💾 Đã lưu vào: {filepath}")
    return filepath
