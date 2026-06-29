import os
from dotenv import load_dotenv
from openai import OpenAI
from crawl_fb import normalize_text, keyword_match

load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
openai_client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None

def llm_check_post(content, keyword):
    if openai_client is None:
        return keyword_match(content, keyword)
    
    short_content = normalize_text(content)[:1500]
    prompt = f"""
Bạn là một trợ lý rà soát dữ liệu.
Nhiệm vụ: Đọc bài post Facebook và xác định xem nội dung có đang đề cập đến thông điệp / từ khóa này hay không.
Cho phép sai số về dấu câu, biểu tượng cảm xúc, hoặc việc chèn các ký tự ngẫu nhiên trong bài.

Từ khóa yêu cầu kiểm tra: "{keyword}"

Nội dung bài viết:
"{short_content}"

Chỉ được trả lời bằng đúng 1 từ tiếng Anh duy nhất:
YES - Nếu bài viết thực sự chứa nội dung ngữ nghĩa hoặc từ khóa trên.
NO - Nếu hoàn toàn không nhắc tới.
"""
    try:
        response = openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=10
        )
        result = response.choices[0].message.content.strip().upper()
        print(f"[LLM Debug] Response: {result}")
        if "YES" in result:
            return True
        return False
    except Exception as e:
        print(f"[LLM Debug] Error: {e}")
        return False

# Test DOM html content
html_content = '''<img alt="🇻🇳"> CỐT CÁCH THANH TAO, TRÍ TUỆ MẪN TIỆP CỦA NHÀ VĂN HÓA LỚN PHẠM VĂN ĐỒNG'''
print("Result:", llm_check_post(html_content, 'CỐT CÁCH THANH TAO, TRÍ TUỆ MẪN TIỆP'))
