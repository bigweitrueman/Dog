#! /usr/bin/env python3
import requests
from urllib.parse import quote
import json
from playsound import playsound
import os
import rospy
from std_msgs.msg import String

class text2speech_class(object):
    def __init__ (self,name):
        self.API_KEY = "YOUR_BAIDU_API_KEY"
        self.SECRET_KEY = "YOUR_BAIDU_SECRET_KEY"
        # 淇濆瓨闊抽鏂囦欢
        self.output_path = '/home/btb/ROS/DOG/src/DOG_TEST/scripts/audio/output.wav'
        # 鍒濆鍖朢OS鑺傜偣
        rospy.init_node(name, anonymous=False)
        rospy.Subscriber('tts_node/tts_text', String, self.text2speech_callback)

    def text2speech(self,text):
        url = "https://tsn.baidu.com/text2audio"
        payload = 'tok=' + self.get_access_token() + '&cuid=U7QocbaCCWHlSJEq4F0x4P8jooCQt1qK&ctp=1&lan=zh&spd=5&pit=5&vol=10&per=1&aue=6'+'&tex='+self.double_urlencode(text)

        headers = {
            'Content-Type': 'application/x-www-form-urlencoded',
            'Accept': '*/*'
        }

        response = requests.request("POST", url, headers=headers, data=payload.encode("utf-8"))

        # 妫€鏌ュ搷搴旀槸鍚︿负闊抽鏂囦欢
        if response.headers.get('Content-Type') == 'audio/wav':
            with open(self.output_path, 'wb') as f:
                f.write(response.content)
            print(f"闊抽鏂囦欢宸蹭繚瀛樺埌: {os.path.abspath(self.output_path)}")
            return self.output_path
        else:
            # 鍙兘鏄敊璇俊鎭?            try:
                error_msg = response.json()
                print(f"璇煶鍚堟垚澶辫触: {error_msg}")
            except:
                print(f"鏈煡閿欒: {response.text}")
            return None

    def get_access_token(self):
        """
        浣跨敤 AK锛孲K 鐢熸垚閴存潈绛惧悕锛圓ccess Token锛?        :return: access_token锛屾垨鏄疦one(濡傛灉閿欒)
        """
        url = "https://aip.baidubce.com/oauth/2.0/token"
        params = {"grant_type": "client_credentials", "client_id": self.API_KEY, "client_secret": self.SECRET_KEY}
        return str(requests.post(url, params=params).json().get("access_token"))

    def double_urlencode(self,text):
        """
        瀵规枃鏈繘琛屽弻閲?URL 缂栫爜锛圲TF-8 缂栫爜锛?
        鍙傛暟:
            text (str): 杈撳叆鏂囨湰锛堜緥濡傦細"浣犲ソ锛乤bc123"锛?
        杩斿洖:
            str: 鍙岄噸 URL 缂栫爜鍚庣殑瀛楃涓诧紙渚嬪锛?%25E4%25BD%25A0%25E5%25A5%25BD%2521abc123"锛?        """
        # 绗竴娆?URL 缂栫爜
        first_encode = quote(text, encoding='utf-8')
        # 绗簩娆?URL 缂栫爜
        double_encode = quote(first_encode, encoding='utf-8')
        return double_encode
    
    def text2speech_callback(self,msg):
        text = msg.data
        try:
            wavepath = self.text2speech(text)
            playsound(wavepath)
        except Exception as e:
            rospy.logerr("鏂囧瓧杞闊虫椂鍑洪敊: %s" % e)

def main():
    try:
        node = text2speech_class('text2speech')
        rospy.spin()
    except KeyboardInterrupt:
        rospy.loginfo('鍏抽棴鑺傜偣')
    finally:
        if 'node' in locals() and node.running:
            node.running = False
        rospy.loginfo("绋嬪簭缁撴潫銆?)


if __name__ == '__main__':
    main()

