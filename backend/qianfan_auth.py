"""
百度千帆 V3 签名鉴权模块
处理 bce-v3/ALTAK-<ak>/<sk> 格式的 AK/SK 鉴权
"""
import hashlib
import hmac
import datetime
import urllib.parse
import requests


def _hmac_sha256(key: bytes, msg: bytes) -> bytes:
    return hmac.new(key, msg, hashlib.sha256).digest()


def _hmac_sha256_hex(key: bytes, msg: bytes) -> str:
    return hmac.new(key, msg, hashlib.sha256).hexdigest()


def sign_request(method: str, uri: str, ak: str, sk: str, params: dict = None, headers: dict = None) -> dict:
    """
    百度 BCE V3 签名算法
    参考: https://cloud.baidu.com/doc/Reference/s/Njwvz1wot
    """
    timestamp = datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')

    # 1. 准备签名头
    auth_string_prefix = f"bce-auth-v1/{ak}/{timestamp}/1800"

    # 2. 计算签名密钥 (SigningKey)
    signing_key = _hmac_sha256(sk.encode('utf-8'), auth_string_prefix.encode('utf-8'))

    # 3. 规范化请求
    # HTTP Method
    canonical_method = method.upper()

    # URI (path component only, url-encoded)
    parsed = urllib.parse.urlparse(uri)
    canonical_uri = urllib.parse.quote(parsed.path, safe='/')

    # Query String (sorted, url-encoded)
    canonical_query = ""
    if params:
        sorted_params = sorted(params.items())
        canonical_query = "&".join([
            f"{urllib.parse.quote(str(k), safe='')}={urllib.parse.quote(str(v), safe='')}"
            for k, v in sorted_params
        ])

    # Headers (只签 Host 和 x-bce-date)
    canonical_headers = "host;qianfan.baidubce.com\nx-bce-date:" + timestamp + "\n"
    signed_headers = "host;x-bce-date"

    # Body hash (空 body 用空字符串的 sha256)
    body = ""
    body_hash = hashlib.sha256(body.encode('utf-8')).hexdigest()

    # 4. 组合 CanonicalRequest
    canonical_request = "\n".join([
        canonical_method,
        canonical_uri,
        canonical_query,
        canonical_headers,
        signed_headers,
        body_hash
    ])

    # 5. 计算签名
    signature = _hmac_sha256_hex(signing_key, canonical_request.encode('utf-8'))

    # 6. 组合 Authorization
    authorization = f"{auth_string_prefix}/{signed_headers}/{signature}"

    # 7. 返回请求头
    request_headers = {
        "Authorization": authorization,
        "x-bce-date": timestamp,
        "Host": "qianfan.baidubce.com",
        "Content-Type": "application/json"
    }
    if headers:
        request_headers.update(headers)

    return request_headers


def get_access_token_via_iam(ak: str, sk: str) -> str:
    """通过 IAM 接口获取 Access Token"""
    try:
        iam_url = "https://iam.bj.baidubce.com/v1/BCE-BEARER/token"
        timestamp = datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')
        auth_prefix = f"bce-auth-v1/{ak}/{timestamp}/3600"

        # 签名
        signing_key = _hmac_sha256(sk.encode('utf-8'), auth_prefix.encode('utf-8'))
        # 对空 POST 请求签名
        canonical_request = f"POST\n/v1/BCE-BEARER/token\n\nhost:iam.bj.baidubce.com\nx-bce-date:{timestamp}\n\nhost;x-bce-date\n{e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855}"
        # 实际上 body hash 是空字符串的 sha256
        body_hash = hashlib.sha256(b"").hexdigest()
        canonical_request = f"POST\n/v1/BCE-BEARER/token\n\nhost:iam.bj.baidubce.com\nx-bce-date:{timestamp}\n\nhost;x-bce-date\n{body_hash}"
        signature = _hmac_sha256_hex(signing_key, canonical_request.encode('utf-8'))
        auth = f"{auth_prefix}/host;x-bce-date/{signature}"

        headers = {
            "Authorization": auth,
            "x-bce-date": timestamp,
            "Host": "iam.bj.baidubce.com",
            "Content-Type": "application/json"
        }

        resp = requests.post(iam_url, headers=headers, json={"durationSeconds": 3600}, timeout=10)
        print(f"[IAM] status={resp.status_code}, body={resp.text[:500]}")
        if resp.status_code == 200:
            data = resp.json()
            return data.get("token", "")
    except Exception as e:
        print(f"[IAM] Error: {e}")
    return ""


def test_qianfan_chat(ak: str, sk: str) -> dict:
    """测试千帆 Chat API 连通性"""
    try:
        url = "https://qianfan.baidubce.com/v2/chat/completions"
        headers = sign_request("POST", url, ak, sk)

        payload = {
            "model": "ernie-4.0-turbo-8k",
            "messages": [
                {"role": "user", "content": "你好"}
            ],
            "max_tokens": 50
        }

        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        print(f"[Chat] status={resp.status_code}, body={resp.text[:500]}")
        return {"status": resp.status_code, "text": resp.text[:500]}
    except Exception as e:
        print(f"[Chat] Error: {e}")
        return {"status": -1, "text": str(e)}
