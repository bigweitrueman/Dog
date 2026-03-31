import json
import base64
import hashlib
import hmac
from datetime import datetime
from time import mktime
from urllib.parse import urlencode
from wsgiref.handlers import format_date_time
import requests
from record_audio import record_audio_to_mp3  # 浣犲凡鏈夌殑褰曢煶妯″潡

# === 閰嶇疆 ===
APPId = "1b5d8a53"
APISecret = "YOUR_IFLYTEK_API_SECRET"
APIKey = "YOUR_IFLYTEK_API_KEY"
GROUP_ID = "iFLYTEK_examples_groupId"


class GenReqUrl:
    def parse_url(self, requset_url):
        stidx = requset_url.index("://")
        host = requset_url[stidx + 3:]
        edidx = host.index("/")
        self.path = host[edidx:]
        self.host = host[:edidx]

    def assemble_ws_auth_url(self, requset_url, api_key, api_secret, method="GET"):
        self.parse_url(requset_url)
        now = datetime.now()
        date = format_date_time(mktime(now.timetuple()))
        signature_origin = f"host: {self.host}\ndate: {date}\n{method} {self.path} HTTP/1.1"
        signature_sha = hmac.new(api_secret.encode('utf-8'),
                                 signature_origin.encode('utf-8'),
                                 digestmod=hashlib.sha256).digest()
        signature_sha = base64.b64encode(signature_sha).decode('utf-8')
        authorization_origin = f'api_key="{api_key}", algorithm="hmac-sha256", headers="host date request-line", signature="{signature_sha}"'
        authorization = base64.b64encode(authorization_origin.encode('utf-8')).decode('utf-8')

        values = {
            "host": self.host,
            "date": date,
            "authorization": authorization
        }
        return requset_url + "?" + urlencode(values)


def build_searchFea_body(mp3_path):
    with open(mp3_path, "rb") as f:
        audioBytes = f.read()

    return {
        "header": {"app_id": APPId, "status": 3},
        "parameter": {
            "s782b4996": {
                "func": "searchFea",
                "groupId": GROUP_ID,
                "topK": 3,
                "searchFeaRes": {
                    "encoding": "utf8",
                    "compress": "raw",
                    "format": "json"
                }
            }
        },
        "payload": {
            "resource": {
                "encoding": "lame",
                "sample_rate": 16000,
                "channels": 1,
                "bit_depth": 16,
                "status": 3,
                "audio": str(base64.b64encode(audioBytes), 'UTF-8')
            }
        }
    }


def recognize_speaker(mp3_path="test.mp3", duration=4, threshold=0.5):
    """
    澹扮汗璇嗗埆灏佽鍑芥暟
    :param mp3_path: 淇濆瓨褰曢煶鐨勮矾寰?    :param duration: 褰曢煶鏃堕暱锛堢锛?    :param threshold: 鍖归厤闃堝€?    :return: (True/False, 鏈€浣冲尮閰嶄俊鎭?None)
    """
    # 褰曢煶淇濆瓨涓簃p3
    record_audio_to_mp3(mp3_path, duration=duration)

    gen_req_url = GenReqUrl()
    body = build_searchFea_body(mp3_path)
    request_url = gen_req_url.assemble_ws_auth_url(
        requset_url='https://api.xf-yun.com/v1/private/s782b4996',
        method="POST",
        api_key=APIKey,
        api_secret=APISecret
    )

    headers = {'content-type': "application/json", 'host': 'api.xf-yun.com', 'appid': APPId}
    response = requests.post(request_url, data=json.dumps(body), headers=headers)
    result_json = json.loads(response.content.decode('utf-8'))

    # 瑙ｆ瀽缁撴灉
    header = result_json.get("header", {})
    if header.get("code", -1) != 0:
        return False, f"鎺ュ彛閿欒: {header.get('message')}"

    payload = result_json.get("payload", {})
    if "searchFeaRes" not in payload:
        return False, "鏈繑鍥?searchFeaRes"

    text_base64 = payload["searchFeaRes"]["text"]
    decoded_str = base64.b64decode(text_base64).decode("utf-8")
    score_list = json.loads(decoded_str).get("scoreList", [])

    if not score_list:
        return False, "澹扮汗搴撴棤鍖归厤"

    best = score_list[0]
    score = best.get("score", 0)

    return (score > threshold), best

