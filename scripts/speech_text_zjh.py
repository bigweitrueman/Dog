#! /usr/bin/env python3
# coding=utf-8
import sys
import json
import base64
import time
import pyaudio
import rospy
from pydub import AudioSegment
from std_msgs.msg import String

IS_PY3 = sys.version_info.major == 3

if IS_PY3:
    from urllib.request import urlopen
    from urllib.request import Request
    from urllib.error import URLError
    from urllib.parse import urlencode

    timer = time.perf_counter
else:
    from urllib2 import urlopen
    from urllib2 import Request
    from urllib2 import URLError
    from urllib import urlencode

    if sys.platform == "win32":
        timer = time.clock
    else:
        timer = time.time

# 鐧惧害璇煶API閰嶇疆
APP_KEY = 'oFBJDTefeE9JVqliGa0x91M7'
SECRET_KEY = 'YOUR_BAIDU_SECRET_KEY'
CUID = '123456PYTHON'
DEV_PID = 1537  # 鏅€氳瘽杈撳叆娉曟ā鍨?ASR_URL = 'http://vop.baidu.com/server_api'
TOKEN_URL = 'http://aip.baidubce.com/oauth/2.0/token'

# 闊抽鍙傛暟
CHUNK = 1024  # 姣忔璇诲彇鐨勯煶棰戞祦闀垮害
FORMAT = pyaudio.paInt16  # 16浣嶉噰鏍?CHANNELS = 1  # 鍗曞０閬?RATE = 16000  # 閲囨牱鐜?

class OneTimeASR:
    def __init__(self):
        self.token = self.fetch_token()
        self.p = pyaudio.PyAudio()

    def fetch_token(self):
        params = {
            'grant_type': 'client_credentials',
            'client_id': APP_KEY,
            'client_secret': SECRET_KEY
        }
        post_data = urlencode(params)
        if IS_PY3:
            post_data = post_data.encode('utf-8')

        req = Request(TOKEN_URL, post_data)
        try:
            f = urlopen(req)
            result_str = f.read()
            if IS_PY3:
                result_str = result_str.decode()
            result = json.loads(result_str)
            return result['access_token']
        except Exception as e:
            print(f"鑾峰彇token澶辫触: {str(e)}")
            return None

    def record_audio(self, record_seconds=10):
        """褰曞埗鎸囧畾鏃堕暱鐨勯煶棰?""
        stream = self.p.open(format=FORMAT,
                             channels=CHANNELS,
                             rate=RATE,
                             input=True,
                             frames_per_buffer=CHUNK)

        print(f"姝ｅ湪褰曢煶({record_seconds}绉?...")
        frames = []

        for _ in range(0, int(RATE / CHUNK * record_seconds)):
            data = stream.read(CHUNK)
            frames.append(data)

        stream.stop_stream()
        stream.close()

        # 杞崲涓哄崟澹伴亾16浣峎AV鏍煎紡
        audio = AudioSegment(
            data=b''.join(frames),
            sample_width=self.p.get_sample_size(FORMAT),
            frame_rate=RATE,
            channels=CHANNELS
        )
        audio = audio.set_channels(1).set_sample_width(2)
        return audio.raw_data

    def recognize_audio(self, audio_data):
        """鍙戦€侀煶棰戝埌鐧惧害API璇嗗埆"""
        speech = base64.b64encode(audio_data)
        if IS_PY3:
            speech = speech.decode('utf-8')

        params = {
            'dev_pid': DEV_PID,
            'format': 'wav',
            'rate': RATE,
            'token': self.token,
            'cuid': CUID,
            'channel': 1,
            'speech': speech,
            'len': len(audio_data)
        }

        try:
            req = Request(ASR_URL, json.dumps(params).encode('utf-8'))
            req.add_header('Content-Type', 'application/json')
            f = urlopen(req)
            result_str = f.read()
            if IS_PY3:
                result_str = result_str.decode('utf-8')

            result = json.loads(result_str)
            if result.get('err_no') == 0:
                return result['result'][0]  # 杩斿洖璇嗗埆鏂囨湰
            else:
                print(f"璇嗗埆閿欒: {result.get('err_msg')}")
                return None
        except Exception as e:
            print(f"API璇锋眰澶辫触: {str(e)}")
            return None

    def speech2text(self):
        if not self.token:
            print("鏃犳硶鑾峰彇token锛岃妫€鏌PI瀵嗛挜")
            return

        # 1. 褰曞埗闊抽
        audio_data = self.record_audio(record_seconds=5)  # 褰曞埗5绉?
        # 2. 璇嗗埆闊抽
        print("姝ｅ湪璇嗗埆...")
        text = self.recognize_audio(audio_data)

        # 3. 杈撳嚭缁撴灉
        if text:
            print(f"{text}")
        else:
            print("璇嗗埆澶辫触")

        # 鍏抽棴闊抽璁惧
        self.p.terminate()
        return text


def main():
    rospy.init_node('command_publisher', anonymous=True)
    pub = rospy.Publisher('vocal_detect/asr_result', String, queue_size=10)
    asr = OneTimeASR()  # 鍒涘缓瀹炰緥

    try:
        #while not rospy.is_shutdown():
            # 1. 璇煶璇嗗埆
            question = asr.speech2text()  # 浣跨敤瀹炰緥璋冪敤鏂规硶

            # 2. 鍙戝竷璇嗗埆缁撴灉
            if question:  # 鍙湁璇嗗埆鎴愬姛鎵嶅彂甯?                message = String()
                message.data = question
                pub.publish(message)
                rospy.loginfo("Published: %s", message.data)

            # 3. 鎺у埗寰幆棰戠巼
            rospy.sleep(1)  # 姣忕妫€娴嬩竴娆?
    except KeyboardInterrupt:
        rospy.loginfo("鐢ㄦ埛涓柇")
    except Exception as e:
        rospy.logerr("鍙戠敓閿欒: %s", str(e))
    finally:
        rospy.loginfo("鍏抽棴鑺傜偣...")
        if hasattr(asr, 'p'):
            asr.p.terminate()  # 纭繚閲婃斁闊抽璧勬簮
        rospy.signal_shutdown("绋嬪簭缁撴潫")


if __name__ == '__main__':
    main()  # 鐩存帴璋冪敤main鍑芥暟
