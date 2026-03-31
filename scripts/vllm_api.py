#! /usr/bin/env python3
from openai import OpenAI
import os
import base64
import cv2


#  base 64 缂栫爜鏍煎紡
def encode_opencv_image(image):
        """灏哋penCV鍥惧儚缂栫爜涓篵ase64瀛楃涓?""
        # 灏哋penCV鍥惧儚(BGR鏍煎紡)杞崲涓篟GB
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        # 灏嗗浘鍍忕紪鐮佷负JPEG鏍煎紡鐨勫瓧鑺傛祦
        success, encoded_image = cv2.imencode(".jpg", image_rgb)
        if not success:
            raise ValueError("Could not encode image")
        # 杞崲涓篵ase64瀛楃涓?        return base64.b64encode(encoded_image).decode("utf-8")

def vllm_model(question,image,prompt):
    # 灏唜xxx/test.png鏇挎崲涓轰綘鏈湴鍥惧儚鐨勭粷瀵硅矾寰?    base64_image = encode_opencv_image(image)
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
                "content": [{"type":"text","text": prompt}]},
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
    #print(completion.choices[0].message.content)
    return completion.choices[0].message.content
    


