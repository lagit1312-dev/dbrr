import sys
from playwright.sync_api import sync_playwright

from config import (
    FB_PAGE_URL, FB_KEYWORD, SCROLL_COUNT, SCROLL_DELAY, MAX_POSTS,
    CHROME_PROFILE_PATH, OUTPUT_DIR
)
from utils import normalize_text, save_results
from crawler import scroll_and_find
from stealth import (
    apply_stealth,
    random_delay,
    get_stealth_browser_args,
    get_random_user_agent,
    get_random_viewport,
)
from logger import logger

def main():
    logger.info("=" * 60)
    logger.info("🔍 CRAWL FACEBOOK PAGE - TÌM POST THEO TỪ KHÓA v2")
    logger.info("   🛡️  Stealth Mode | 📖 Click Xem thêm")
    logger.info("=" * 60)

    # Lấy URL và từ khóa từ .env, nếu không có thì hỏi
    page_url = FB_PAGE_URL
    if not page_url:
        page_url = input("\n🌐 Nhập URL Facebook Page: ").strip()
    if not page_url:
        logger.error("❌ URL không được để trống! Hãy set FB_PAGE_URL trong .env")
        sys.exit(1)

    if not page_url.startswith("http"):
        page_url = "https://www.facebook.com/" + page_url

    keyword = FB_KEYWORD
    if not keyword:
        keyword = input("🔑 Nhập từ khóa cần tìm: ").strip()
    if not keyword:
        logger.error("❌ Từ khóa không được để trống! Hãy set FB_KEYWORD trong .env")
        sys.exit(1)

    logger.info(f"\n{'=' * 60}")
    logger.info(f"  📌 Page: {page_url}")
    logger.info(f"  📌 Từ khóa: \"{keyword}\"")
    logger.info(f"  📌 Scroll: {SCROLL_COUNT} lần")
    logger.info(f"  📌 Max: {MAX_POSTS} bài")
    logger.info(f"{'=' * 60}")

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
        logger.info(f"  🔗 Đang truy cập: {page_url}")
        page.goto(page_url, wait_until="domcontentloaded", timeout=60000)
        random_delay(2.0, 3.0)

        # Zoom ra 60%
        logger.info("  🔍 Đang scale trang web về 60% để nhìn được nhiều bài hơn...")
        page.evaluate("document.body.style.zoom = '60%'")
        random_delay(1.0, 1.5)

        # Check đăng nhập
        is_logged_in = page.evaluate("() => !document.querySelector('input[name=\"email\"]')")

        if not is_logged_in:
            logger.error("\n❌ Chưa đăng nhập! Chạy 'python open.py' trước.")
            browser.close()
            sys.exit(1)

        logger.info("  ✅ Đã đăng nhập!")

        logger.info(f"\n{'=' * 60}")
        logger.info(f"📡 BẮT ĐẦU CRAWL - Từ khóa: \"{keyword}\"")
        logger.info(f"{'=' * 60}")

        matched = scroll_and_find(page, keyword, SCROLL_COUNT, SCROLL_DELAY, MAX_POSTS)

        # Kết quả
        if matched:
            logger.info(f"\n{'=' * 60}")
            logger.info(f"📊 KẾT QUẢ: {len(matched)} bài chứa \"{keyword}\"")
            logger.info(f"{'=' * 60}")

            for i, post in enumerate(matched):
                author = post.get('author', 'N/A')[:50]
                preview = normalize_text(post['content'])[:150]
                logger.info(f"\n{'─' * 40}")
                logger.info(f"Bài #{i+1}")
                logger.info(f"  👤 Tác giả:   {author}")
                logger.info(f"  📝 Nội dung:  {preview}...")
                logger.info(f"  👍 Reactions: {post.get('reactions') or 'N/A'}")
                logger.info(f"  💬 Comments:  {post.get('comments') or 'N/A'}")
                logger.info(f"  🔄 Shares:    {post.get('shares') or 'N/A'}")
                if post.get('postUrl'):
                    logger.info(f"  🔗 Link:      {post['postUrl']}")

            save_results(matched, keyword, page_url, OUTPUT_DIR)
        else:
            logger.warning(f"\n⚠️  Không tìm thấy bài nào chứa \"{keyword}\"")

        input("\n⏸️  Nhấn Enter để đóng trình duyệt...")
        browser.close()

    logger.info("✅ Hoàn tất!")

if __name__ == "__main__":
    main()
