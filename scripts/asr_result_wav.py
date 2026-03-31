#! /usr/bin/env python3
# coding=utf-8
import sys
import json
import base64
import time
import rospy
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
        # On most other platforms the best timer is time.time()
        timer = time.time

APP_KEY = 'oFBJDTefeE9JVqliGa0x91M7'
SECRET_KEY = 'YOUR_BAIDU_SECRET_KEY'


# 闇€瑕佽瘑鍒殑鏂囦欢
AUDIO_FILE = '/home/btb/ROS/DOG/src/DOG_TEST/scripts/audio/converted_audio.wav'  # 鍙敮鎸?pcm/wav/amr 鏍煎紡锛屾瀬閫熺増棰濆鏀寔m4a 鏍煎紡
# 鏂囦欢鏍煎紡
FORMAT = AUDIO_FILE[-3:]  # 鏂囦欢鍚庣紑鍙敮鎸?pcm/wav/amr 鏍煎紡锛屾瀬閫熺増棰濆鏀寔m4a 鏍煎紡

CUID = '123456PYTHON'
# 閲囨牱鐜?RATE = 16000  # 鍥哄畾鍊?
# 鏅€氱増

DEV_PID = 1537  # 1537 琛ㄧず璇嗗埆鏅€氳瘽锛屼娇鐢ㄨ緭鍏ユ硶妯″瀷銆傛牴鎹枃妗ｅ～鍐橮ID锛岄€夋嫨璇█鍙婅瘑鍒ā鍨?ASR_URL = 'http://vop.baidu.com/server_api'
SCOPE = 'audio_voice_assistant_get'  # 鏈夋scope琛ㄧず鏈塧sr鑳藉姏锛屾病鏈夎鍦ㄧ綉椤甸噷鍕鹃€夛紝闈炲父鏃х殑搴旂敤鍙兘娌℃湁

#娴嬭瘯鑷缁冨钩鍙伴渶瑕佹墦寮€浠ヤ笅淇℃伅锛?鑷缁冨钩鍙版ā鍨嬩笂绾垮悗锛屾偍浼氱湅瑙?绗簩姝ワ細鈥溾€濊幏鍙栦笓灞炴ā鍨嬪弬鏁皃id:8001锛宮odelid:1234鈥濓紝鎸夌収杩欎釜淇℃伅鑾峰彇 dev_pid=8001锛宭m_id=1234
# DEV_PID = 8001 ;
# LM_ID = 1234 ;

# 鏋侀€熺増 鎵撳紑娉ㄩ噴鐨勮瘽璇峰～鍐欒嚜宸辩敵璇风殑appkey appSecret 锛屽苟鍦ㄧ綉椤典腑寮€閫氭瀬閫熺増锛堝紑閫氬悗鍙兘浼氭敹璐癸級

# DEV_PID = 80001
# ASR_URL = 'http://vop.baidu.com/pro_api'
# SCOPE = 'brain_enhanced_asr'  # 鏈夋scope琛ㄧず鏈夋瀬閫熺増鑳藉姏锛屾病鏈夎鍦ㄧ綉椤甸噷寮€閫氭瀬閫熺増

# 蹇界暐scope妫€鏌ワ紝闈炲父鏃х殑搴旂敤鍙兘娌℃湁
# SCOPE = False

class DemoError(Exception):
    pass


"""  TOKEN start """

TOKEN_URL = 'http://aip.baidubce.com/oauth/2.0/token'


def fetch_token():
    params = {'grant_type': 'client_credentials',
              'client_id': APP_KEY,
              'client_secret': SECRET_KEY}
    post_data = urlencode(params)
    if (IS_PY3):
        post_data = post_data.encode( 'utf-8')
    req = Request(TOKEN_URL, post_data)
    try:
        f = urlopen(req)
        result_str = f.read()
    except URLError as err:
        print('token http response http code : ' + str(err.code))
        result_str = err.read()
    if (IS_PY3):
        result_str =  result_str.decode()

    #(result_str)
    result = json.loads(result_str)
    #print(result)
    if ('access_token' in result.keys() and 'scope' in result.keys()):
        #print(SCOPE)
        if SCOPE and (not SCOPE in result['scope'].split(' ')):  # SCOPE = False 蹇界暐妫€鏌?            raise DemoError('scope is not correct')
        #print('SUCCESS WITH TOKEN: %s  EXPIRES IN SECONDS: %s' % (result['access_token'], result['expires_in']))
        return result['access_token']
    else:
        raise DemoError('MAYBE API_KEY or SECRET_KEY not correct: access_token or scope not found in token response')

"""  TOKEN end """

def speech2text():
    token = fetch_token()
    speech_data = []
    with open(AUDIO_FILE, 'rb') as speech_file:
        speech_data = speech_file.read()

    length = len(speech_data)
    if length == 0:
        raise DemoError('file %s length read 0 bytes' % AUDIO_FILE)
    speech = base64.b64encode(speech_data)
    if (IS_PY3):
        speech = str(speech, 'utf-8')
    params = {'dev_pid': DEV_PID,
             #"lm_id" : LM_ID,    #娴嬭瘯鑷缁冨钩鍙板紑鍚椤?              'format': FORMAT,
              'rate': RATE,
              'token': token,
              'cuid': CUID,
              'channel': 1,
              'speech': speech,
              'len': length
              }
    post_data = json.dumps(params, sort_keys=False)
    # print post_data
    req = Request(ASR_URL, post_data.encode('utf-8'))
    req.add_header('Content-Type', 'application/json')
    try:
        begin = timer()
        f = urlopen(req)
        result_str = f.read()
        #print ("Request time cost %f" % (timer() - begin))
    except URLError as err:
        print('asr http response http code : ' + str(err.code))
        result_str = err.read()

    if (IS_PY3):
        result_str = str(result_str, 'utf-8')

    try:
        result = json.loads(result_str)
        if result.get('err_no') == 0:
            recognized_text = result['result'][0]
            #print(recognized_text)

            # 淇濆瓨绾枃鏈粨鏋?            '''
            with open("recognized_text.txt", "w", encoding='utf-8') as f:
                f.write(recognized_text)
            '''
        else:
            print(f"璇嗗埆澶辫触锛岄敊璇爜: {result.get('err_no')}, 閿欒淇℃伅: {result.get('err_msg')}")
    except json.JSONDecodeError:
        print("鏃犳硶瑙ｆ瀽API鍝嶅簲:", result_str)
    return recognized_text

def main():
    rospy.init_node('command_publisher', anonymous=True)
    pub = rospy.Publisher('vocal_detect/asr_result', String, queue_size=10)
    
    try:
        question = speech2text()
        message = String()
        message.data = question
        pub.publish(message)
        rospy.loginfo("Published: %s", message.data)
        
    except EOFError:
        # 澶勭悊鍙兘鐨勮緭鍏ラ敊璇?
        print("speech2text error")

    finally:
        rospy.loginfo("鍏抽棴鑺傜偣...")
        rospy.signal_shutdown("绋嬪簭缁撴潫")

if __name__ == '__main__':
    main()
