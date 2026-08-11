import os
import subprocess
import requests
import minecraft_launcher_lib as mll
import json

def find_neoforge_version(install_dir="C:\\gcl"):
    if not os.path.exists(install_dir):
        return None
    try:
        installed = mll.utils.get_installed_versions(install_dir)
    except Exception:
        return None
    for v in installed:
        if 'neoforge' in v['id'].lower():
            return v['id']
    return None

def is_neoforge_installed(install_dir="C:\\gcl"):
    return find_neoforge_version(install_dir) is not None

def install_minecraft_neoforge(version_id="1.21.1", neoforge_version="21.1.233", install_dir="C:\\gcl"):
    os.makedirs(install_dir, exist_ok=True)
    existing = find_neoforge_version(install_dir)
    if existing:
        print(f"Версия с Neoforge уже установлена: {existing}")
        return existing

    print("📦 Установка ванильной версии Minecraft...")
    mll.install.install_minecraft_version(version_id, install_dir)

    installer_url = f"https://maven.neoforged.net/releases/net/neoforged/neoforge/{neoforge_version}/neoforge-{neoforge_version}-installer.jar"
    installer_path = os.path.join(install_dir, "neoforge-installer.jar")
    print("⬇️ Скачивание установщика Neoforge...")
    response = requests.get(installer_url, stream=True)
    if response.status_code != 200:
        raise Exception(f"Не удалось скачать установщик Neoforge: {response.status_code}")
    with open(installer_path, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)

    print("⚙️ Запуск установщика Neoforge...")
    result = subprocess.run(
        ["java", "-jar", installer_path, "--installClient", install_dir],
        capture_output=True,
        text=True
    )
    if result.returncode != 0:
        raise Exception(f"Ошибка установки Neoforge: {result.stderr}")

    os.remove(installer_path)

    found = find_neoforge_version(install_dir)
    if not found:
        found = f"{version_id}-neoforge-{neoforge_version}"

    create_launcher_profiles(install_dir, found)
    print(f"✅ Установка завершена. Найдена версия: {found}")
    return found

def create_launcher_profiles(install_dir, version_id):
    profiles_path = os.path.join(install_dir, "launcher_profiles.json")
    if os.path.exists(profiles_path):
        return
    profile_data = {
        "profiles": {
            "GoidaCraft": {
                "name": "GoidaCraft",
                "lastVersionId": version_id,
                "gameDir": install_dir,
                "javaDir": "",
                "javaArgs": "-Xmx2048M -Xms2048M",
                "resolution": {"width": 1920, "height": 1080}
            }
        },
        "selectedProfile": "GoidaCraft",
        "clientToken": "00000000-0000-0000-0000-000000000000"
    }
    with open(profiles_path, "w") as f:
        json.dump(profile_data, f, indent=4)