import time
import random
from matcher import llm_check_post, keyword_match
from config import USE_LLM, openai_client
from browser_actions import click_see_more_buttons, extract_all_posts
from stealth import human_mouse_move
from get_post_id import get_facebook_post_id
from logger import logger
def scroll_and_find(page, keyword, scroll_count, scroll_delay, max_posts):
    """Scroll page và tìm bài post chứa từ khóa"""
    matched_posts = []
    seen_hashes = set()
    total_scanned = 0

    for i in range(scroll_count):
        logger.info(f"\n{'─' * 50}")
        logger.info(f"📜 Scroll lần {i + 1}/{scroll_count}")

        # Bỏ qua việc ấn "Xem thêm" để lướt siêu nhanh, thay vì bung toàn bộ bài
        # click_see_more_buttons(page)
        # time.sleep(0.2)

        # 3. Trích xuất bài post
        posts = extract_all_posts(page)
        logger.debug(f"  [Debug] Tìm thấy {len(posts)} bài viết trên màn hình.")
        new_scanned = 0
        new_matched = 0

        for post in posts:
            # Tránh trùng lặp
            content_hash = hash(post["content"][:300])
            if content_hash in seen_hashes:
                continue
            seen_hashes.add(content_hash)
            total_scanned += 1
            new_scanned += 1

            # In nội dung post ra terminal để theo dõi
            logger.info(f"\n  🔍 Đang check bài viết:\n{'-'*50}\n{post['content']}\n{'-'*50}")

            # Sử dụng LLM hoặc Keyword Match cơ bản
            is_match = False
            
            if USE_LLM:
                # Sàng lọc sơ bộ: nếu content quá ngắn hoặc hoàn toàn không có tí chữ nào liên quan thì cũng bỏ qua LLM luôn
                if len(post["content"]) > 10 and openai_client is not None: 
                    is_match = llm_check_post(post["content"], keyword)
            else:
                is_match = keyword_match(post["content"], keyword)

            if is_match:
                matched_posts.append(post)
                new_matched += 1
                author = post['author'][:30] if post['author'] else '???'
                preview = post['content'][:100].replace('\n', ' ')
                logger.info(f"\n  🎯 TÌM THẤY BÀI MỚI! (Bài #{total_scanned}) | {author}")
                logger.info(f"     🔗 Link: {post['postUrl'] or 'Không tìm thấy link'}")
                logger.info(f"     📝 \"{preview}...\"")
                logger.info(f"     👍 Reactions: {post['reactions'] or '?'} | 💬 Comments: {post['comments'] or '?'} | 🔄 Shares: {post['shares'] or '?'}")
                
                logger.info("\n  🛑 Đã tìm thấy bài post trùng khớp! Dừng lướt và lưu vào file output...")
                
                link_id = post.get('linkId')
                if link_id:
                    try:
                        loc = page.locator(f"id={link_id}")
                        loc.scroll_into_view_if_needed()
                        
                        # Tự động di chuột qua thẻ thời gian để Facebook JS render URL thật (chứa "/posts/")
                        loc.hover()
                        page.wait_for_timeout(500)
                        
                        # Lấy lại href mới nhất vừa được Render
                        real_href = loc.get_attribute("href")
                        if real_href:
                            if real_href.startswith("/"):
                                real_href = "https://www.facebook.com" + real_href
                            post['postUrl'] = real_href
                            logger.info(f"  🔗 [Cập nhật Link] Lấy được Link chuẩn: {real_href[:60]}...")
                        
                        # Tiếp tục thực hiện chuột phải
                        loc.click(button="right")
                        logger.info("  🖱️  Đã CLICK CHUỘT PHẢI vào thẻ thời gian của bài viết trên trình duyệt!")
                    except Exception as e:
                        logger.warning(f"  ⚠️ Lỗi khi tương tác thẻ thời gian: {e}")
                else:
                    logger.warning("  ⚠️ Không tìm thấy thẻ thời gian để click.")

                # Clean up URL (Xóa bỏ __cft__ và __tn__ khỏi chuỗi url nếu Facebook cố ý gài vào liên kết)
                if post.get('postUrl'):
                    clean_url = post['postUrl']
                    # Cắt mọi thứ từ ?__cft__ hoặc &__cft__ trở đi
                    if '__cft__[' in clean_url:
                        clean_url = clean_url.split('__cft__[')[0]
                        if clean_url.endswith('?') or clean_url.endswith('&'):
                            clean_url = clean_url[:-1]
                            
                    # Tích hợp API convert url thành facebook.com/post_id
                    logger.info("  🔄 Đang gọi API convert link sang dạng ID...")
                    api_url = get_facebook_post_id(clean_url)
                    
                    if api_url:
                        post['postUrl'] = api_url
                        logger.info(f"  ✅ Đã convert link thành công: {api_url}")
                    else:
                        post['postUrl'] = clean_url
                        logger.warning("  ⚠️ Convert link thất bại, dùng link fallback.")

                return matched_posts

        if new_scanned > 0:
            logger.info(f"  📊 Quét thêm {new_scanned} bài (Tổng: {total_scanned} đã quét | {len(matched_posts)} khớp)")

        if len(matched_posts) >= max_posts:
            logger.info(f"\n🎯 Đã đủ {max_posts} bài!")
            break

        # 4. Scroll xuống một bước ngắn gọn hơn để không bị sót bài
        scroll_pixels = random.randint(500, 1000)
        page.evaluate(f"window.scrollBy(0, {scroll_pixels})")

        # 5. Delay ngắn chờ load network (giảm mạnh để lướt mượt hơn)
        delay = random.uniform(0.5, 0.8)
        time.sleep(delay)

        # 6. Di chuột ngẫu nhiên (hiếm khi)
        if random.random() < 0.1:
            human_mouse_move(page)

        # 7. Rất hiếm khi scroll lên 1 chút
        if random.random() < 0.05:
            page.evaluate(f"window.scrollBy(0, -{random.randint(100, 200)})")
            time.sleep(random.uniform(1.0, 2.0))

    return matched_posts[:max_posts]
