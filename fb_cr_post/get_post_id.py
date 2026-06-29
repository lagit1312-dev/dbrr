import requests
import sys
from logger import logger
def get_facebook_post_id(url: str) -> str:
    """
    Gửi request lên API của traodoisub để lấy ID bài viết Facebook.
    Trở về link theo định dạng: https://www.facebook.com/{post_id}
    """
    api_endpoint = "https://id.traodoisub.com/api.php"
    
    # Payload gửi đi dưới dạng form-data với key là 'link'
    data = {
        "link": url
    }
    
    try:
        response = requests.post(api_endpoint, data=data, timeout=15)
        response.raise_for_status()
        
        # Parse JSON
        result = response.json()
        
        # Lấy post_id từ JSON (Ưu tiên key 'post_id', dự phòng key 'id')
        post_id = result.get("post_id") or result.get("id")
        
        if post_id:
            return f"https://www.facebook.com/{post_id}"
        else:
            logger.error(f"❌ API trả về nhưng không chứa 'post_id'. Chi tiết response:\n{result}")
            return None
            
    except requests.exceptions.RequestException as e:
        logger.error(f"❌ Lỗi kết nối HTTP khi gọi API: {e}")
        return None
    except ValueError:
        logger.error(f"❌ Lỗi: API không trả về định dạng JSON hợp lệ. Text trả về:\n{response.text}")
        return None

if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Nhận link trực tiếp từ argument của terminal
        input_link = sys.argv[1]
    else:
        # Xin người dùng nhập link nếu không truyền argument
        input_link = input("🔗 Nhập đường link Facebook cần convert: ").strip()
        
    if input_link:
        fb_post_url = get_facebook_post_id(input_link)
        if fb_post_url:
            logger.info("\n✅ Link kết quả:")
            logger.info(fb_post_url)
    else:
        logger.warning("⚠️ Bạn chưa nhập đường link!")
