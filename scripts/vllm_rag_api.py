#! /usr/bin/env python3
import os
from http import HTTPStatus
from dashscope import Application
import base64
from oss2 import Auth, Bucket
import cv2

output_path = "/home/btb/ROS/DOG/src/DOG_TEST/scripts/picture/picture.jpg"
def save_opencv_image(image,quality=95):
    """灏?OpenCV 鍥惧儚淇濆瓨涓?JPG 鏂囦欢
    
    鍙傛暟:
        image: OpenCV 鍥惧儚锛圔GR 鏍煎紡锛?        output_path: 杈撳嚭鏂囦欢璺緞锛堝 "output.jpg"锛?        quality: JPG 鍘嬬缉璐ㄩ噺锛?-100锛岄粯璁?95锛?    """
    # 灏?BGR 杞崲涓?RGB锛堝彲閫夛紝鍙栧喅浜庢槸鍚﹂渶瑕?RGB 鏍煎紡淇濆瓨锛?    #image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    
    # 淇濆瓨涓?JPG 鏂囦欢
    success = cv2.imwrite(
        output_path,
        image,  # 鎴栫洿鎺ョ敤 image锛圔GR 鏍煎紡锛?        [cv2.IMWRITE_JPEG_QUALITY, quality]
    )

    if not success:
        raise ValueError(f"Could not save image to {output_path}")
def get_url(picture_path):
    # 閰嶇疆AK/SK鍜孍ndpoint
    auth = Auth('YOUR_ALIYUN_ACCESS_KEY_ID', 'YOUR_ALIYUN_ACCESS_KEY_SECRET')
    bucket = Bucket(auth, 'https://oss-cn-shanghai.aliyuncs.com', 'vl-test1')

    # 涓婁紶鍥剧墖
    with open(picture_path, 'rb') as f:
        bucket.put_object('example/image.jpg', f)

    # 鐢熸垚URL锛堝叕鍏辫Bucket锛?    image_url = bucket.sign_url('GET', 'example/image.jpg', expires=3600 * 24 * 365)  # 闀挎湡鏈夋晥
    print("image_url:"+image_url)
    return image_url

def vllm_rag_api(question,image):
    save_opencv_image(image)
    response = Application.call(
        # 鑻ユ病鏈夐厤缃幆澧冨彉閲忥紝鍙敤鐧剧偧API Key灏嗕笅琛屾浛鎹负锛歛pi_key="sk-xxx"銆備絾涓嶅缓璁湪鐢熶骇鐜涓洿鎺ュ皢API Key纭紪鐮佸埌浠ｇ爜涓紝浠ュ噺灏慉PI Key娉勯湶椋庨櫓銆?        api_key="YOUR_DASHSCOPE_API_KEY",
        app_id='8238b6e97ad74a04a0bd2a6173cea1da',# 鏇挎崲涓哄疄闄呯殑搴旂敤 ID
        messages = [ {"role": "user", "content": question}],
        image_list = [get_url(output_path)],
        rag_options={
            "pipeline_ids": ["4jlvb3ztx4"] # 鏇挎崲涓哄疄闄呯殑鐭ヨ瘑搴揑D,閫楀彿闅斿紑澶氫釜
        }
        )

    if response.status_code != HTTPStatus.OK:
        print(f'request_id={response.request_id}')
        print(f'code={response.status_code}')
        print(f'message={response.message}')
        print(f'璇峰弬鑰冩枃妗ｏ細https://help.aliyun.com/zh/model-studio/developer-reference/error-code')
    else:
        print(response.output.text)
        return response.output.text



