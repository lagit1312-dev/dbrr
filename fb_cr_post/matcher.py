import string
from utils import normalize_text
from config import openai_client
from logger import logger
def keyword_match(content, keyword):
    """So sánh từ khóa linh hoạt: bỏ qua khoảng trắng, xuống dòng, hoa/thường, hỗ trợ match theo tỷ lệ từ"""
    content_norm = normalize_text(content).lower()
    keyword_norm = normalize_text(keyword).lower()

    # Match chính xác sau khi chuẩn hóa
    if keyword_norm in content_norm:
        return True

    translator = str.maketrans('', '', string.punctuation)
    words = [w.translate(translator) for w in keyword_norm.split() if len(w.translate(translator)) > 1]
    
    if len(words) > 2:
        # Kiểm tra tỷ lệ từ xuất hiện, yêu cầu phải chứa 100% các từ chính trong từ khóa thì mới match
        # (Để tránh bắt nhầm "Đồng chí Phạm Văn Đồng" khi tìm "Trí tuệ mẫn tiệp Phạm Văn Đồng")
        found_count = sum(1 for w in words if w in content_norm)
        if found_count == len(words):
            return True

    return False

def llm_check_post(content, keyword):
    """Sử dụng LLM để kiểm tra xem bài post có thực sự liên quan đến từ khóa / chủ đề không (Semantic search)"""
    if openai_client is None:
        return keyword_match(content, keyword)
    
    # Rút gọn content để tránh tốn token quá mức
    short_content = normalize_text(content)[:2500]
    
    try:
        response = openai_client.chat.completions.create(
            model="gemini-3.0-flash",
            temperature=0,
            messages=[
                {
                    "role": "system",
                    "content": "Bạn là chuyên gia kiểm duyệt nội dung văn bản. Chỉ trả lời duy nhất 'True' hoặc 'False'."
                },
                {
                    "role": "user",
                    "content": f'Đọc kỹ đoạn văn bản sau. Đoạn văn bản này có THỰC SỰ CHỨA từ khóa hoặc nói trực tiếp về nội dung "{keyword}" hay không?\n\nLUẬT: CHỈ được dựa vào đúng những chữ có trong đoạn văn bản bên dưới. TUYỆT ĐỐI KHÔNG sử dụng kiến thức bên ngoài để suy diễn.\n\nPOST:\n{short_content}\n\nTrả lời:\nTrue (nếu văn bản chứa từ khóa/nội dung này)\nFalse (nếu không)'
                }
            ],
            # Bỏ max_tokens vì một số phiên bản Local Proxy (Gemini-FastAPI) sẽ bị văng lỗi 
            # "Stream interrupted or truncated" nếu bị ngắt ép token đột ngột giữa chừng.
        )
        result = response.choices[0].message.content.strip()
        
        # In ra log debug để người dùng dễ quan sát model trả về gì
        logger.debug(f"    [LLM Debug] Result: {result}")
        
        if "TRUE" in result.upper():
            return True
        return False
    except Exception as e:
        # Ẩn thông báo lỗi đi để bot lướt mượt mà không làm rác log màn hình
        # print(f"    [LLM Debug] Fallback sang Keyword Match vì API bận...")
        return keyword_match(content, keyword)
