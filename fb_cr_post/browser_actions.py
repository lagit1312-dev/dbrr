import time
from logger import logger
def click_see_more_buttons(page):
    """Click tất cả nút 'Xem thêm' / 'See more' để mở rộng nội dung bài post"""
    try:
        clicked = page.evaluate("""() => {
            let count = 0;
            // Tìm tất cả các nút "Xem thêm" / "See more" / "See More"
            const allElements = document.querySelectorAll('div[role="button"], span[role="button"]');
            for (const el of allElements) {
                const text = el.innerText?.trim().toLowerCase() || '';
                if (text === 'xem thêm' || text === 'see more' || text === 'xem thêm...' || text === 'see more...') {
                    el.click();
                    count++;
                }
            }

            // Cách 2: tìm qua text content
            const allSpans = document.querySelectorAll('span');
            for (const span of allSpans) {
                const text = span.innerText?.trim().toLowerCase() || '';
                if ((text === 'xem thêm' || text === 'see more') && span.closest('[role="button"]')) {
                    span.closest('[role="button"]').click();
                    count++;
                }
            }

            return count;
        }""")
        if clicked > 0:
            logger.info(f"  📖 Đã click {clicked} nút 'Xem thêm'")
            time.sleep(1.5)  # Chờ nội dung mở rộng
        return clicked
    except Exception:
        return 0

def extract_all_posts(page):
    """Trích xuất TẤT CẢ bài post hiện có trong DOM theo cấu trúc HTML mới nhất"""
    posts_data = page.evaluate("""() => {
        const posts = [];
        
        // Cốt lõi: Chỉ những BÀI VIẾT (Posts) mới có thẻ chứa thuộc tính data-ad-comet-preview="message".
        // Những Bình luận (Comments) sẽ KHÔNG có thẻ này. Dùng nó làm mỏ neo sẽ lọc 100% comment.
        const messageElements = document.querySelectorAll('div[data-ad-comet-preview="message"], div[data-ad-preview="message"]');
        
        let debugSkipped = 0;
        let debugTotal = messageElements.length;
        
        messageElements.forEach((msg, index) => {
            // Từ nội dung chữ, lùi lên các thẻ cha để xác định Khung Bao Bọc (Container) chứa tác giả, nút like...
            let container = msg;
            for(let i=0; i<15; i++) {
                if (container.parentElement) {
                    container = container.parentElement;
                    // Dừng lại nếu chạm đúng thẻ có role article chuẩn
                    if (container.getAttribute('role') === 'article') break;
                    
                    // Nếu không có role article, dừng lại nếu thấy vùng chứa Action bar (Nút Like, Bình luận, Chia sẻ)
                    const tempText = container.textContent || '';
                    if ((tempText.includes('Bình luận') || tempText.includes('Comment')) && container.querySelectorAll('div[role="button"]').length > 2) {
                         // Tiến lên thêm 2 lớp để bao trọn cả Header (chứa tên tác giả)
                         if (container.parentElement) container = container.parentElement;
                         if (container.parentElement) container = container.parentElement;
                         break;
                    }
                }
            }

            try {
                // --- Nội dung bài post ---
                let textContent = msg.innerText || '';
                
                // Bỏ qua nếu quá ngắn
                if (textContent.trim().length < 10) return;

                // --- Tác giả ---
                let author = '';
                const authorEl = container.querySelector('h2 b, h2 strong, h3 a, h4 a, strong a, h2, h3, h4');
                if (authorEl) {
                    author = authorEl.innerText.trim();
                }

                // --- Link bài post ---
                let postUrl = '';
                
                // Mở rộng viền quét link - vì đôi khi thẻ ngày tháng vô tình bị nổi ra ngoài container do CSS
                let searchArea = container;
                if (!searchArea.querySelector('a[href*="__cft__"]')) {
                    if (searchArea.parentElement) searchArea = searchArea.parentElement;
                }

                const allLinks = Array.from(searchArea.querySelectorAll('a'));
                let targetLinkEl = null;
                
                // 0. Nhận diện chuẩn xác khu vực Header của bài viết (Nơi chứa Avatar, Tên tác giả, và Ngày giờ)
                let headerBlock = null;
                const authorElement = container.querySelector('h2, h3, h4, strong');
                if (authorElement) {
                    // Đi ngược lên khoảng 3 thẻ cha để bao lấy chọn vẹn khối Avatar + Header
                    headerBlock = authorElement.parentElement?.parentElement?.parentElement;
                }
                
                let specificLink = null;
                if (headerBlock) {
                    // Thẻ thời gian thường là thẻ a trong header, nhưng không chứa thẻ img (Avatar) và không phải là thẻ Tên tác giả
                    const headerLinks = Array.from(headerBlock.querySelectorAll('a[role="link"]'));
                    for (let l of headerLinks) {
                        if (!l.querySelector('img') && l.innerText !== author) {
                            // Thẻ thời gian thường có aria-labelledby (tooltip ngày giờ)
                            if (l.getAttribute('aria-labelledby') || l.querySelector('span[style*="absolute"]')) {
                                specificLink = l;
                                break;
                            }
                        }
                    }
                }

                if (!specificLink) {
                    // Fallback theo class (Dành cho trang Page)
                    const exactAClass = "x1i10hfl xjbqb8w x1ejq31n x18oe1m7 x1sy0etr xstzfhl x972fbf x10w94by x1qhh985 x14e42zd x9f619 x1ypdohk xt0psk2 x3ct3a4 xdj266r x14z9mp xat24cr x1lziwak xexx8yu xyri2b x18d9i69 x1c1uobl x16tdsg8 x1hl2dhg xggy1nq x1a2a7pz xkrqix3 x1sur9pj xi81zsa x1s688f";
                    specificLink = searchArea.querySelector(`a[class="${exactAClass}"]`);
                }
                
                if (!specificLink) {
                    // Fallback theo div
                    const parentDiv = searchArea.querySelector('div.xdj266r.x14z9mp.xat24cr.x1lziwak.xexx8yu.xyri2b.x18d9i69.x1c1uobl.x6s0dn4.x17zd0t2.x78zum5.x1q0g3np.x1a02dak');
                    if (parentDiv) specificLink = parentDiv.querySelector('a[role="link"][tabindex="0"]');
                }

                targetLinkEl = specificLink;

                // 1. Quét tìm Link chứa thực sự thuộc về Post (vì "specificLink" của FB có thể găm href ảo)
                let postUrlCandidates = [];
                for (const link of allLinks) {
                    let h_attr = link.getAttribute('href') || '';
                    let h_prop = link.href || '';
                    let h = h_attr.length > h_prop.length ? h_attr : h_prop;
                    
                    if (!h) continue;
                    if (h.includes('hashtag') || h.includes('comment_id') || h.includes('hovercard')) continue;
                    
                    // URL Thật của post thường chứa cấu trúc này (Thêm story_fbid và fbid= cho Profile)
                    if (h.includes('/posts/') || h.includes('/permalink/') || h.includes('story_fbid=') || h.includes('fbid=') || h.includes('pfbid') || h.includes('/videos/') || h.includes('/photos/')) {
                        postUrlCandidates.push(h);
                    }
                }

                // Ưu tiên các url có kèm __cft__ nếu có thể (làm link dẫn gốc), hoặc link đầu tiên
                if (postUrlCandidates.length > 0) {
                    postUrl = postUrlCandidates.find(u => u.includes('__cft__')) || postUrlCandidates[0];
                }
                
                // Cứu cánh: nếu tất cả nỗ lực trên hỏng mà targetLinkEl có href, xài tạm
                if (!postUrl && targetLinkEl) {
                    let tha = targetLinkEl.getAttribute('href') || '';
                    let thp = targetLinkEl.href || '';
                    postUrl = tha.length > thp.length ? tha : thp;
                }

                // Nếu là link rút gọn, tự động thêm đuôi của Facebook
                if (postUrl && postUrl.startsWith('/')) {
                    postUrl = 'https://www.facebook.com' + postUrl;
                }

                let linkId = '';
                if (targetLinkEl) {
                    linkId = 'fb-time-link-' + index;
                    targetLinkEl.setAttribute('id', linkId);
                }

                // Nếu là link rút gọn, tự động thêm đuôi của Facebook
                if (postUrl && postUrl.startsWith('/')) {
                    postUrl = 'https://www.facebook.com' + postUrl;
                }
                
                // Chú ý: TUYỆT ĐỐI KHÔNG DÙNG HÀM XÓA `__cft__` NỮA, trả về nguyên bản chuỗi dài lằng ngoằng của Facebook.

                // Helper function dọn dẹp và tính số của FB ngay tại Front-end
                function parseFbNumber(str) {
                    if (!str) return 0;
                    let s = str.toString().toLowerCase().trim();
                    if (!s) return 0;
                    
                    let multiplier = 1;
                    if (s.includes('k')) {
                        multiplier = 1000;
                        s = s.replace('k', '');
                    } else if (s.includes('m') || s.includes('tr')) {
                        multiplier = 1000000;
                        s = s.replace(/m|tr/g, '');
                    }
                    // VD: 1,5 -> 1.5;  2.4 -> 2.4; 1.000 -> 1000
                    // Cách làm an toàn cho FB tiếng Việt: 1.000 thường là 1 ngàn, nhưng 1,5K là dấu phẩy
                    if (multiplier === 1) {
                        // Nếu là số thường (không có K hay M) thì dấu phẩy/chấm đều chỉ là phân cách hàng nghìn
                        s = s.replace(/[\.,]/g, '');
                    } else {
                        // Nếu có K/M thì dấu , hoặc . đều là dấu thập phân (1,5K hoặc 1.5K)
                        s = s.replace(',', '.');
                    }
                    
                    const num = parseFloat(s);
                    return isNaN(num) ? 0 : Math.floor(num * multiplier);
                }

                // --- Reactions ---
                let reactionsTotal = 0;
                const reactionContainers = container.querySelectorAll('[aria-label]');
                for (const el of reactionContainers) {
                    const label = el.getAttribute('aria-label') || '';
                    if (label.includes('Thích:') || label.includes('Yêu thích:') || label.includes('Haha:') || label.includes('Wow:') || label.includes('Buồn:') || label.includes('Phẫn nộ:')) {
                        // Lấy riêng chữ số ra
                        let match = label.match(/[\d\.,]+/);
                        if (match) {
                            reactionsTotal += parseFbNumber(match[0]);
                        }
                    } else if (/^\d/.test(label) && (/like|thích|reaction|cảm xúc/i.test(label))) {
                        // Nếu là dạng tắt kiểu "120 cảm xúc"
                        let match = label.match(/^([\d\.,]+[kkmtr]*)/i);
                        if (match) {
                            reactionsTotal += parseFbNumber(match[1]);
                        }
                        break; // Nếu gặp dạng gom chung là thoát luôn, tránh cộng đè
                    }
                }
                
                let reactions = reactionsTotal.toString();

                // --- Comments & Shares ---
                let commentsStr = '';
                let sharesStr = '';
                
                // Tránh lỗi regex nối chuỗi của textContent (VD: 1732,4K137Viết bình luận)
                const innerText = container.innerText || '';
                const cleanText = innerText.replace(/viết bình luận|write a comment/ig, '');

                const commentMatch = cleanText.match(/([\d.,]+\s*[KkMm]?)\s*(bình luận|comments?)/i);
                if (commentMatch) commentsStr = commentMatch[1].trim();

                const shareMatch = cleanText.match(/([\d.,]+\s*[KkMm]?)\s*(lượt chia sẻ|chia sẻ|shares?)/i);
                if (shareMatch) sharesStr = shareMatch[1].trim();

                // FB giao diện mới ẩn chữ, chỉ dùng icon + số (VD: 2,4K và 137). Button chứa chúng CHỈ chứa số!
                if (!commentsStr || !sharesStr) {
                    let numBtns = [];
                    // Lọc qua các nút bấm trong bài post
                    let btns = container.querySelectorAll('div[role="button"], span[role="button"]');
                    for (let b of btns) {
                        let t = (b.innerText || '').trim();
                        // Nếu text của thẻ chỉ thuần là 1 con số đếm (bỏ qua nút có text như "Tất cả cảm xúc", "Bình luận")
                        if (/^[\d.,]+\s*[KkMm]?$/.test(t)) {
                            numBtns.push(t);
                        }
                    }
                    
                    // Thường khu vực tương tác chứa: [Số Comment, Số Share]
                    if (numBtns.length >= 2) {
                        if (!commentsStr) commentsStr = numBtns[0];
                        if (!sharesStr) sharesStr = numBtns[1];
                    } else if (numBtns.length === 1) {
                        if (!commentsStr) commentsStr = numBtns[0];
                    }
                }
                
                let comments = parseFbNumber(commentsStr).toString();
                let shares = parseFbNumber(sharesStr).toString();

                // --- Hình ảnh ---
                const imageCount = container.querySelectorAll('img[src*="scontent"], img[src*="fbcdn"]').length;

                // --- Kiểm tra trùng lặp ---
                let isDuplicate = false;
                for (let p of posts) {
                    if (p.content === textContent) {
                        isDuplicate = true;
                        break;
                    }
                }

                if (!isDuplicate) {
                    posts.push({
                        index: index,
                        author: author,
                        content: textContent,
                        contentLength: textContent.length,
                        postUrl: postUrl,
                        linkId: linkId,
                        reactions: reactions,
                        comments: comments,
                        shares: shares,
                        imageCount: imageCount,
                    });
                }
            } catch (e) {
                // Ignore errors
            }
        });

        return {
            totalElements: debugTotal,
            skippedComments: debugSkipped,
            extractedPosts: posts
        };
    }""")
    
    # In ra debug log để người dùng xem
    total_elements = posts_data.get("totalElements", 0)
    skipped = posts_data.get("skippedComments", 0)
    extracted = posts_data.get("extractedPosts", [])
    
    logger.debug(f"    [Trace] HTML quét được {total_elements} thẻ article, bỏ qua {skipped} thẻ comment. Trích xuất thành công: {len(extracted)}.")
    return extracted
