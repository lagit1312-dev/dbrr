import sys
import time
from playwright.sync_api import sync_playwright

from config import CHROME_PROFILE_PATH
from utils import normalize_text
from stealth import (
    apply_stealth,
    random_delay,
    get_stealth_browser_args,
    get_random_user_agent,
    get_random_viewport,
)
from logger import logger
from browser_actions import click_see_more_buttons, extract_all_posts
import json

def crawl_single_post(url):
    logger.info("=" * 60)
    logger.info("🔍 CRAWL FACEBOOK SINGLE POST v1")
    logger.info("=" * 60)

    if not url.startswith("http"):
        url = "https://www.facebook.com/" + url

    logger.info(f"  📌 Link: {url}")

    # Mở trình duyệt
    logger.info("\n🌐 Đang mở trình duyệt (stealth)...")
    with sync_playwright() as p:
        viewport = get_random_viewport()
        user_agent = get_random_user_agent()

        browser = p.chromium.launch_persistent_context(
            user_data_dir=CHROME_PROFILE_PATH,
            headless=False,
            viewport=viewport,
            user_agent=user_agent,
            locale="vi-VN",
            timezone_id="Asia/Ho_Chi_Minh",
            args=get_stealth_browser_args(),
            ignore_default_args=["--enable-automation"],
        )

        page = browser.new_page()
        apply_stealth(page)

        # Vào page
        logger.info(f"  🔗 Đang truy cập: {url}")
        page.goto(url, wait_until="domcontentloaded", timeout=60000)
        random_delay(3.0, 5.0)

        # Zoom ra 60%
        logger.info("  🔍 Đang scale trang web về 60%...")
        page.evaluate("document.body.style.zoom = '60%'")
        random_delay(1.0, 1.5)

        # Check đăng nhập
        is_logged_in = page.evaluate("() => !document.querySelector('input[name=\"email\"]')")
        if not is_logged_in:
            logger.error("\n❌ Chưa đăng nhập! Chạy 'python open.py' trước.")
            browser.close()
            sys.exit(1)
        logger.info("  ✅ Đã đăng nhập!")

        logger.info("\n📖 Đang click 'Xem thêm' nếu có...")
        click_see_more_buttons(page)

        logger.info("📡 Đang lấy dữ liệu từ bài viết...")
        posts = extract_all_posts(page)

        if not posts:
            logger.warning("  ⚠️ Không tìm được cấu trúc bài post nào trên trang. (Có thể trang bị lỗi hoặc cấu trúc HTML khác biệt)")
            input("\n⏸️ Nhấn Enter để đóng trình duyệt...")
            sys.exit(0)

        # Vì trang một post thường post cần tìm sẽ là post đầu tiên mạnh nhất cản giữa màn hình, hoặc duy nhất.
        post = posts[0] 
        # Khuyến nghị lấy post có content dài nhất nếu có nhiều div
        for p_item in posts:
            if len(p_item['content']) > len(post['content']):
                post = p_item

        author = post.get('author', 'N/A')
        content = normalize_text(post['content'])
        logger.info(f"\n{'=' * 60}")
        logger.info(f"📊 KẾT QUẢ TRÍCH XUẤT:")
        logger.info(f"{'=' * 60}")
        logger.info(f"  👤 Tác giả:   {author}")
        logger.info(f"  📝 Nội dung:\n{'-'*50}\n{content}\n{'-'*50}")
        logger.info(f"  👍 Reactions: {post.get('reactions') or 'N/A'}")
        logger.info(f"  💬 Comments:  {post.get('comments') or 'N/A'}")
        logger.info(f"  🔄 Shares:    {post.get('shares') or 'N/A'}")
        logger.info(f"  📸 Số ảnh:    {post.get('image_count') or 0}")
        logger.info(f"  🔗 Link gốc:  {url}")
        logger.info(f"{'=' * 60}")

        # Xử lý lưu ra JSON
        # json_str = json.dumps(post, ensure_ascii=False, indent=2)
        # print(json_str)

        input("\n⏸️  Nhấn Enter để đóng trình duyệt...")

if __name__ == "__main__":
    url_input = ""
    if len(sys.argv) > 1:
        url_input = sys.argv[1]
    else:
        url_input = input("🔗 Nhập URL bài đăng cần crawl: ").strip()

    if url_input:
        crawl_single_post(url_input)
    else:
        logger.warning("⚠️ Chưa nhập URL")
