import os
import requests
import zipfile
import json
from datetime import datetime
from core.auth import SERVER_URL

def get_build_info(build_name):
    """Запрашивает у сервера информацию о сборке."""
    try:
        resp = requests.get(f"{SERVER_URL}/api/get_build_info?name={build_name}", timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            if data.get('success'):
                return data['build']
        return None
    except:
        return None

def get_local_build_info(build_name, install_dir):
    """Читает локальный файл с версией сборки."""
    info_file = os.path.join(install_dir, f"{build_name}.json")
    if os.path.exists(info_file):
        try:
            with open(info_file, 'r') as f:
                return json.load(f)
        except:
            return None
    return None

def save_local_build_info(build_name, version, hash_val, install_dir):
    """Сохраняет информацию о локальной сборке."""
    info = {'version': version, 'hash': hash_val, 'updated_at': datetime.now().isoformat()}
    with open(os.path.join(install_dir, f"{build_name}.json"), 'w') as f:
        json.dump(info, f)

def download_and_extract_build(url, build_name, install_dir):
    """Скачивает архив и распаковывает в папку игры."""
    zip_path = os.path.join(install_dir, f"{build_name}.zip")
    response = requests.get(url, stream=True)
    if response.status_code != 200:
        raise Exception(f"Ошибка скачивания: {response.status_code}")
    with open(zip_path, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(install_dir)
    os.remove(zip_path)

def check_and_update_build(build_name, install_dir, progress_callback=None):
    """
    Проверяет наличие обновления сборки.
    Возвращает (need_update, new_version, message).
    """
    remote = get_build_info(build_name)
    if not remote:
        return False, None, "Сборка не найдена на сервере"
    local = get_local_build_info(build_name, install_dir)
    if local and local.get('version') == remote['version'] and local.get('hash') == remote.get('hash'):
        return False, remote['version'], "Сборка актуальна"
    # Нужно обновление
    try:
        if progress_callback:
            progress_callback(0, f"Скачивание {build_name}...")
        download_and_extract_build(remote['url'], build_name, install_dir)
        if progress_callback:
            progress_callback(100, "Обновление завершено")
        save_local_build_info(build_name, remote['version'], remote.get('hash'), install_dir)
        return True, remote['version'], f"Обновлено до версии {remote['version']}"
    except Exception as e:
        return False, None, f"Ошибка обновления: {e}"