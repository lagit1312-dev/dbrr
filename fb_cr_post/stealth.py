"""
Stealth Utilities - Chống phát hiện Bot Facebook
=================================================
Các hàm hỗ trợ giả lập hành vi người dùng thật
để tránh bị Facebook phát hiện là bot.
"""

import random
import time
from logger import logger

def apply_stealth(page):
    """Inject JavaScript để ẩn dấu hiệu automation của Playwright"""

    # Ẩn navigator.webdriver
    page.add_init_script("""
        // Ẩn webdriver flag
        Object.defineProperty(navigator, 'webdriver', {
            get: () => undefined
        });

        // Fake plugins (browser thật luôn có plugins)
        Object.defineProperty(navigator, 'plugins', {
            get: () => {
                const plugins = [
                    { name: 'Chrome PDF Plugin', filename: 'internal-pdf-viewer' },
                    { name: 'Chrome PDF Viewer', filename: 'mhjfbmdgcfjbbpaeojofohoefgiehjai' },
                    { name: 'Native Client', filename: 'internal-nacl-plugin' },
                ];
                plugins.length = 3;
                return plugins;
            }
        });

        // Fake languages
        Object.defineProperty(navigator, 'languages', {
            get: () => ['vi-VN', 'vi', 'en-US', 'en']
        });

        // Ẩn automation flags
        delete window.cdc_adoQpoasnfa76pfcZLmcfl_Array;
        delete window.cdc_adoQpoasnfa76pfcZLmcfl_Promise;
        delete window.cdc_adoQpoasnfa76pfcZLmcfl_Symbol;

        // Override permissions
        const originalQuery = window.navigator.permissions.query;
        window.navigator.permissions.query = (parameters) => (
            parameters.name === 'notifications' ?
                Promise.resolve({ state: Notification.permission }) :
                originalQuery(parameters)
        );

        // Fake chrome runtime
        window.chrome = {
            runtime: {},
            loadTimes: function() {},
            csi: function() {},
            app: { isInstalled: false }
        };

        // Fake WebGL vendor
        const getParameter = WebGLRenderingContext.prototype.getParameter;
        WebGLRenderingContext.prototype.getParameter = function(parameter) {
            if (parameter === 37445) return 'Intel Inc.';
            if (parameter === 37446) return 'Intel Iris OpenGL Engine';
            return getParameter.call(this, parameter);
        };
    """)


def random_delay(min_sec=1.0, max_sec=3.0):
    """Delay ngẫu nhiên giống hành vi người thật"""
    delay = random.uniform(min_sec, max_sec)
    time.sleep(delay)
    return delay


def human_scroll(page, direction="down"):
    """Scroll giống người thật: khoảng cách ngẫu nhiên, tốc độ khác nhau"""
    if direction == "down":
        # Scroll xuống với khoảng cách ngẫu nhiên
        scroll_amount = random.randint(300, 800)
    else:
        scroll_amount = -random.randint(100, 300)

    # Smooth scroll
    page.evaluate(f"""
        (async () => {{
            const delay = ms => new Promise(r => setTimeout(r, ms));
            const totalScroll = {scroll_amount};
            const steps = {random.randint(3, 8)};
            const stepSize = totalScroll / steps;

            for (let i = 0; i < steps; i++) {{
                window.scrollBy(0, stepSize);
                await delay({random.randint(50, 150)});
            }}
        }})()
    """)

    # Nghỉ ngẫu nhiên sau khi scroll
    random_delay(1.5, 4.0)


def human_mouse_move(page):
    """Di chuột ngẫu nhiên trên trang giống người thật"""
    try:
        viewport = page.viewport_size
        if not viewport:
            return

        # Di chuột tới vị trí ngẫu nhiên
        x = random.randint(100, viewport["width"] - 100)
        y = random.randint(100, viewport["height"] - 100)
        page.mouse.move(x, y, steps=random.randint(5, 15))

        # Đôi khi hover vào 1 element
        if random.random() < 0.3:
            random_delay(0.5, 1.5)
    except Exception:
        pass


def simulate_reading(post_count):
    """Mô phỏng thời gian đọc bài - người thật không scroll liên tục"""
    if post_count > 0 and post_count % random.randint(3, 6) == 0:
        pause = random.uniform(3.0, 8.0)
        logger.info(f"  ☕ Tạm dừng {pause:.1f}s (giả lập đọc bài)...")
        time.sleep(pause)


def get_stealth_browser_args():
    """Các arguments cho browser để ẩn dấu hiệu automation"""
    return [
        "--disable-blink-features=AutomationControlled",
        "--disable-infobars",
        "--disable-dev-shm-usage",
        "--disable-gpu",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-extensions",
        "--disable-popup-blocking",
    ]


def get_random_user_agent():
    """Trả về User-Agent ngẫu nhiên giống Chrome thật"""
    agents = [
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    ]
    return random.choice(agents)


def get_random_viewport():
    """Trả về viewport size ngẫu nhiên nhưng hợp lý"""
    viewports = [
        {"width": 1366, "height": 768},
        {"width": 1440, "height": 900},
        {"width": 1536, "height": 864},
        {"width": 1280, "height": 800},
        {"width": 1920, "height": 1080},
        {"width": 1600, "height": 900},
    ]
    return random.choice(viewports)
