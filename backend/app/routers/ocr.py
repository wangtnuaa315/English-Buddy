"""
OCR 图片识别 API
"""
import base64

from fastapi import APIRouter, UploadFile, File

from app.services.qwen_service import qwen_service
from app.services.dict_service import dict_service
from app.prompts.tutor import OCR_RECOGNITION_PROMPT

router = APIRouter()


@router.post("/recognize")
async def recognize_image(file: UploadFile = File(...)):
    """
    识别图片中的英语内容
    
    1. 接收上传的图片
    2. 转为 base64 → 调用 Qwen-VL
    3. 解析识别结果
    4. 匹配词库补充详情
    """
    # 读取图片并转为 base64
    image_data = await file.read()
    base64_image = base64.b64encode(image_data).decode("utf-8")
    image_url = f"data:image/{file.content_type or 'jpeg'};base64,{base64_image}"

    # 调用 Qwen-VL 识别
    result_text = await qwen_service.vision(image_url, OCR_RECOGNITION_PROMPT)

    # 尝试解析 JSON 结果
    import json
    try:
        # 尝试从回复中提取 JSON
        # Qwen 可能会在 JSON 前后添加一些文字说明
        json_start = result_text.find("{")
        json_end = result_text.rfind("}") + 1
        if json_start >= 0 and json_end > json_start:
            result = json.loads(result_text[json_start:json_end])
        else:
            result = {"words": [], "sentences": [], "context": result_text}
    except json.JSONDecodeError:
        result = {"words": [], "sentences": [], "context": result_text}

    # 匹配词库，为识别到的单词补充详细信息
    word_details = []
    for word in result.get("words", []):
        detail = dict_service.lookup(word)
        if detail:
            word_details.append(detail.model_dump())
        else:
            # 词库中没有的，只返回基本信息
            word_details.append({
                "word": word,
                "phonetic": "",
                "meaning": "",
                "in_dictionary": False,
            })

    return {
        "recognized_words": result.get("words", []),
        "recognized_sentences": result.get("sentences", []),
        "context": result.get("context", ""),
        "word_details": word_details,
    }
