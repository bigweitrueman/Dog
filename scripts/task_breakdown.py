#! /usr/bin/env python3
import os
from openai import OpenAI

TASK_BRESKDOWN_PROMPT = '''
浣犳槸涓€涓彁鍙栨枃鏈腑涓讳綋鐨勫伐鍏凤紝鐢ㄦ埛灏嗕細缁欎綘涓€鏉℃枃鏈寚浠わ紝璇ユ寚浠や腑鍖呭惈涓€涓富浣擄紝浣犻渶瑕佸皢鍏舵彁鍙栧嚭鏉ヤ綔涓鸿繑鍥炲€笺€?绀轰緥锛?    杈撳叆锛氳窡韪互涓嬪墠闈㈢殑绾㈢悆    杈撳嚭锛氱孩鐞?    杈撳叆锛氳窡韪墠闈㈡鑹茬殑绠卞瓙    杈撳嚭锛氭鑹茬殑绠卞瓙
    杈撳叆锛氳窡韪乏鍓嶆柟绾㈣壊鐨勮嫻鏋? 杈撳嚭锛氱孩鑹茬殑鑻规灉
娉ㄦ剰锛氬浜庣墿浣撶殑褰㈠璇嶄篃瑕佷綔涓鸿緭鍑?
'''
def task_breakdown(question):
    client = OpenAI(
        # 鑻ユ病鏈夐厤缃幆澧冨彉閲忥紝璇风敤鐧剧偧API Key灏嗕笅琛屾浛鎹负锛歛pi_key="sk-xxx",
        api_key="YOUR_DASHSCOPE_API_KEY", 
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )
    completion = client.chat.completions.create(
        model="qwen-long", 
        messages=[
            {'role': 'system', 'content': TASK_BRESKDOWN_PROMPT},
            {'role': 'user', 'content': question}],
        )
        
    print(completion.choices[0].message.content)
    return completion.choices[0].message.content
