"""
Mở Facebook để đăng nhập (lần đầu)
Sử dụng stealth mode để tránh bị phát hiện bot.
"""

from playwright.sync_api import sync_playwright
from stealth import apply_stealth, get_stealth_browser_args, get_random_user_agent, get_random_viewport
from logger import logger
profile_path = "./chrome_profile"

with sync_playwright() as p:
    viewport = get_random_viewport()
    browser = p.chromium.launch_persistent_context(
        user_data_dir=profile_path,
        headless=False,
        viewport=viewport,
        user_agent=get_random_user_agent(),
        locale="vi-VN",
        timezone_id="Asia/Ho_Chi_Minh",
        args=get_stealth_browser_args(),
        ignore_default_args=["--enable-automation"],
    )

    page = browser.new_page()
    apply_stealth(page)

    page.goto("https://facebook.com")

    input("Press Enter to close...")
    browser.close()