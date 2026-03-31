#! /usr/bin/env python3
from openai import OpenAI
import os
import base64

VLM_DETECT_PROMPT = '''
浣犵幇鍦ㄦ槸涓€鍙満鍣ㄧ嫍锛屼綘韬笂瀹夎鐨勬憚鍍忓ご鏄綘鐨勭溂鐫涘畠灏嗕細鎹曡幏鍒板綋鍓嶇湅鍒扮殑鍥惧儚銆?鎴戝皢浼氱粰浣犱竴涓洰鏍囷紝浣犻渶瑕佸厛鎵惧埌杩欎釜鐩爣鐒跺悗鍒ゆ柇璇ョ洰鏍囧湪鍥惧儚鐨勫乏杈广€佸彸杈硅繕鏄涓棿銆?濡傛灉璇ョ洰鏍囧湪鍥惧儚鐨勫乏杈瑰垯杈撳嚭锛氬乏;
濡傛灉璇ョ洰鏍囧湪鍥惧儚鐨勫彸杈瑰垯杈撳嚭锛氬彸;
濡傛灉璇ョ洰鏍囧湪鍥惧儚鐨勪腑闂村垯杈撳嚭锛氭;
濡傛灉鍥惧儚涓病鏈夎鐩爣鍒欒緭鍑猴細Noobject
涓嶇敤杈撳嚭鎬濊€冭繃绋嬶紝鍙渶瑕佽緭鍑虹粨鏋滃嵆鍙€?'''

#  base 64 缂栫爜鏍煎紡
def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")

def vlm_detect(question):
    # 灏唜xxx/test.png鏇挎崲涓轰綘鏈湴鍥惧儚鐨勭粷瀵硅矾寰?    base64_image = encode_image("/home/btb/ROS/turtle_test/src/turtle_model/scripts/picture/captured_image.jpg")
    client = OpenAI(
        # 鑻ユ病鏈夐厤缃幆澧冨彉閲忥紝璇风敤鐧剧偧API Key灏嗕笅琛屾浛鎹负锛歛pi_key="sk-xxx"
        api_key="YOUR_DASHSCOPE_API_KEY",
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )

    completion = client.chat.completions.create(
        model="qwen-vl-max-latest",
        messages=[
            {
                "role": "system",
                "content": [{"type":"text","text": VLM_DETECT_PROMPT}]},
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/png;base64,{base64_image}"}, 
                    },
                    {"type": "text", "text": question},
                ],
            }
        ],
    )
    print(completion.choices[0].message.content)
    return completion.choices[0].message.content
    

#if __name__ == "__main__":
#  question = input("璇疯緭鍏ヤ綘瑕佹娴嬬殑鐩爣锛?)
#  VLM_DETECT(question)
