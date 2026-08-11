import requests
import json

SERVER_URL = "https://goida.okakmine.fun"  # ваш сервер

def get_public_ip():
    try:
        resp = requests.get("https://api.ipify.org?format=json", timeout=5)
        if resp.status_code == 200:
            return resp.json().get("ip")
    except:
        pass
    try:
        resp = requests.get("https://httpbin.org/ip", timeout=5)
        if resp.status_code == 200:
            return resp.json().get("origin")
    except:
        pass
    return None

def request_code(username):
    try:
        resp = requests.post(f"{SERVER_URL}/api/request_code", json={"username": username}, timeout=5)
        if resp.status_code == 200:
            try:
                data = resp.json()
                return data.get("success"), data.get("message", "Код отправлен")
            except json.JSONDecodeError:
                return False, "Ошибка ответа сервера (не JSON)"
        else:
            try:
                error = resp.json().get("error", "Ошибка запроса")
            except:
                error = f"Ошибка {resp.status_code}: {resp.text[:100]}"
            return False, error
    except Exception as e:
        return False, str(e)

def verify_code(username, code):
    try:
        resp = requests.post(f"{SERVER_URL}/api/verify_code", json={"username": username, "code": code}, timeout=5)
        if resp.status_code == 200:
            try:
                data = resp.json()
                if data.get('success'):
                    return True, data.get('token'), data.get('uuid'), data.get('role', 'player')
                else:
                    return False, None, None, None
            except json.JSONDecodeError:
                return False, None, None, None
        else:
            return False, None, None, None
    except Exception:
        return False, None, None, None

def check_status(username, token):
    try:
        resp = requests.post(f"{SERVER_URL}/api/check_status", json={"username": username, "token": token}, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            return data.get('success'), data.get('role'), data.get('banned'), data.get('ban_reason')
        return False, None, False, None
    except:
        return False, None, False, None

def send_heartbeat(username, token):
    try:
        resp = requests.post(f"{SERVER_URL}/api/heartbeat", json={"username": username, "token": token}, timeout=3)
        return resp.status_code == 200
    except:
        return False

def get_online_list():
    try:
        resp = requests.get(f"{SERVER_URL}/api/online_list", timeout=5)
        if resp.status_code == 200:
            return resp.json().get('online', [])
    except:
        pass
    return []