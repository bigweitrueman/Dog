#!/usr/bin/env python3
# coding=utf-8
#speech-text-lxy1.py
import sys
import json
import base64
import pyaudio
import rospy
from pydub import AudioSegment
from pydub.effects import high_pass_filter
from std_msgs.msg import String
from playsound import playsound
from speaker_recognizer import recognize_speaker
# Python鐗堟湰鍏煎澶勭悊
IS_PY3 = sys.version_info.major == 3
if IS_PY3:
    from urllib.request import urlopen, Request
    from urllib.error import URLError
    from urllib.parse import urlencode
else:
    from urllib2 import urlopen, Request, URLError
    from urllib import urlencode

# 鐧惧害璇煶API閰嶇疆
API_CONFIG = {
    'APP_KEY': 'oFBJDTefeE9JVqliGa0x91M7',
    'SECRET_KEY': 'YOUR_BAIDU_SECRET_KEY',
    'CUID': 'ros_voice_client',
    'DEV_PID': 1537,  # 鏅€氳瘽杈撳叆娉曟ā鍨?    'ASR_URL': 'http://vop.baidu.com/server_api',
    'TOKEN_URL': 'http://aip.baidubce.com/oauth/2.0/token'
}

# 闊抽鍙傛暟
AUDIO_CONFIG = {
    'CHUNK': 1024,
    'FORMAT': pyaudio.paInt16,
    'CHANNELS': 1,
    'RATE': 16000,
    'SILENCE_THRESH': 500,
    'RECORD_DURATION': 5.0
}


class VoiceCommandRecognizer:
    def __init__(self):
        self.keyword = rospy.get_param('~keyword', '鏃鸿储')
        self.token = None
        self.audio_interface = pyaudio.PyAudio()
        self.stream = None
        self._init_asr_service()

    def _init_asr_service(self):
        """鍒濆鍖栬闊宠瘑鍒湇鍔?""
        retry_count = 0
        while not rospy.is_shutdown() and retry_count < 3:
            self.token = self._fetch_token()
            if self.token:
                rospy.loginfo("璇煶鏈嶅姟鍒濆鍖栧畬鎴?)
                break
            retry_count += 1
            rospy.logwarn(f"璇煶鏈嶅姟鍒濆鍖栧け璐ワ紝姝ｅ湪閲嶈瘯({retry_count}/3)...")
            rospy.sleep(1)

    def _fetch_token(self):
        """鑾峰彇鐧惧害API璁块棶浠ょ墝"""
        params = {
            'grant_type': 'client_credentials',
            'client_id': API_CONFIG['APP_KEY'],
            'client_secret': API_CONFIG['SECRET_KEY']
        }
        try:
            req = Request(API_CONFIG['TOKEN_URL'],
                          urlencode(params).encode('utf-8') if IS_PY3 else urlencode(params))
            with urlopen(req, timeout=5) as f:
                result = json.loads(f.read().decode())
                return result.get('access_token')
        except Exception as e:
            rospy.logerr(f"鑾峰彇Token澶辫触: {str(e)}")
            return None

    def _process_audio(self, frames):
        """闊抽棰勫鐞嗭細鏍煎紡杞崲+闄嶅櫔"""
        audio = AudioSegment(
            data=b''.join(frames),
            sample_width=self.audio_interface.get_sample_size(AUDIO_CONFIG['FORMAT']),
            frame_rate=AUDIO_CONFIG['RATE'],
            channels=AUDIO_CONFIG['CHANNELS']
        )
        return high_pass_filter(
            audio.set_channels(1).set_sample_width(2),
            cutoff=300
        ).raw_data

    def _recognize(self, audio_data):
        """璋冪敤鐧惧害API璇嗗埆闊抽"""
        params = {
            'dev_pid': API_CONFIG['DEV_PID'],
            'format': 'wav',
            'rate': AUDIO_CONFIG['RATE'],
            'token': self.token,
            'cuid': API_CONFIG['CUID'],
            'channel': 1,
            'speech': base64.b64encode(audio_data).decode('utf-8'),
            'len': len(audio_data)
        }
        try:
            req = Request(API_CONFIG['ASR_URL'],
                          json.dumps(params).encode('utf-8'))
            req.add_header('Content-Type', 'application/json')
            with urlopen(req, timeout=10) as f:
                result = json.loads(f.read().decode())
                if result.get('err_no') == 0:
                    return result['result'][0]
                rospy.logwarn(f"璇嗗埆閿欒: {result.get('err_msg')}")
        except Exception as e:
            rospy.logerr(f"API璇锋眰澶辫触: {str(e)}")
        return None

    def listen_for_command(self,pub_aff):
        """鎸佺画鐩戝惉鐩村埌妫€娴嬪埌鍏抽敭璇?""
        if self.stream is None:
            self.stream = self.audio_interface.open(
                format=AUDIO_CONFIG['FORMAT'],
                channels=AUDIO_CONFIG['CHANNELS'],
                rate=AUDIO_CONFIG['RATE'],
                input=True,
                frames_per_buffer=AUDIO_CONFIG['CHUNK']
            )

        #rospy.loginfo(f"绛夊緟...")
        try:
            # 褰曞埗2绉掗煶棰戝潡
            frames = [
                self.stream.read(AUDIO_CONFIG['CHUNK'])
                for _ in range(0, int(AUDIO_CONFIG['RATE'] / AUDIO_CONFIG['CHUNK'] * 2))
            ]

            # 璇嗗埆鍐呭
            text = self._recognize(self._process_audio(frames))
            if text and self.keyword in text:
                print("妫€娴嬭瘝宸茶瘑鍒?)
                rospy.loginfo("杩涘叆澹扮汗璇嗗埆闃舵...")
                #澹扮汗璇嗗埆
                success, info = recognize_speaker(mp3_path="test.mp3", duration=4)

                if success:
                    playsound("/home/btb/python-test/one.wav")
                    rospy.loginfo(f"澹扮汗璇嗗埆閫氳繃: {info}")
                    
                    # 鉁?杩欓噷鎺ㄩ€佷翰瀵嗗害浜嬩欢
                    try:
                        msg = {
                            "owner_id": info["featureId"],   # 澹扮汗璇嗗埆杩斿洖鐨?id
                            "event": "voice"                 # 浜嬩欢绫诲瀷
                        }
                        event_msg = String()
                        event_msg.data = json.dumps(msg, ensure_ascii=False)
                        pub_aff.publish(event_msg)
                        rospy.loginfo(f"鉁?宸叉帹閫佷翰瀵嗗害浜嬩欢: {event_msg.data}")
                    except Exception as e:
                        rospy.logerr(f"鎺ㄩ€佷翰瀵嗗害浜嬩欢澶辫触: {e}")

                        rospy.loginfo(f"寮€濮嬪彂甯冨懡浠わ紝{int(AUDIO_CONFIG['RECORD_DURATION'])}绉掑綍闊?..")
                else:
                    rospy.logwarn(f"澹扮汗璇嗗埆澶辫触: {info}")
                    return None
                # 褰曞埗瀹屾暣鎸囦护
                frames = [
                    self.stream.read(AUDIO_CONFIG['CHUNK'])
                    for _ in range(0, int(
                        AUDIO_CONFIG['RATE'] / AUDIO_CONFIG['CHUNK'] * AUDIO_CONFIG['RECORD_DURATION']))
                ]
                return self._recognize(self._process_audio(frames))
            return None
        except Exception as e:
            rospy.logerr(f"褰曢煶寮傚父: {str(e)}")
            return None

    def release(self):
        """瀹夊叏閲婃斁璧勬簮"""
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
        if hasattr(self, 'audio_interface'):
            self.audio_interface.terminate()


def main():
    rospy.init_node('voice_command_recognizer', log_level=rospy.INFO)
    pub = rospy.Publisher('vocal_detect/asr_result', String, queue_size=10)
    pub_aff = rospy.Publisher('affinity_event', String, queue_size=10,latch=True)
    recognizer = VoiceCommandRecognizer()

    if not recognizer.token:
        rospy.logerr("璇煶鏈嶅姟鍒濆鍖栧け璐ワ紝璇锋鏌ョ綉缁滃拰API閰嶇疆")
        return

    try:
        while not rospy.is_shutdown():
            command = recognizer.listen_for_command(pub_aff)
            if command:
                pub.publish(String(command))
                rospy.loginfo(f"鎵ц鎸囦护: {command}")

            rospy.sleep(0.1)
    except KeyboardInterrupt:
        rospy.loginfo("鐢ㄦ埛缁堟")
    finally:
        recognizer.release()
        rospy.loginfo("璇煶璇嗗埆鑺傜偣宸插叧闂?)


if __name__ == '__main__':
    main()
