#! /usr/bin/env python3
import requests
import json


def llm_model(question):
    url = "https://qianfan.baidubce.com/v2/app/conversation/runs"

    payload = json.dumps({
        "app_id": "9de70258-bbc3-4a42-aa75-27ac1e7cc427",
        "query": question,
        "conversation_id": "e67f8b38-7441-43fb-9ae3-f07d290bd58b",
        "stream": False
    }, ensure_ascii=False)
    headers = {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer bce-v3/ALTAK-qPMLuDB9Olx9bBxaGMR85/339121744eb95524af52654cac4cfcb80a37ff0c'
    }

    response = requests.request("POST", url, headers=headers, data=payload.encode("utf-8"))

    #print(response.text)
    responsetest2json = json.loads(response.text)
    answer = responsetest2json["answer"]
    print(answer)
    return answer


if __name__ == '__main__':
    llm_model("郑州的温度是多少")
