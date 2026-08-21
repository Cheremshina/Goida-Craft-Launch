import subprocess
import minecraft_launcher_lib as mll
from .downloader import find_neoforge_version

def launch_minecraft(config, client_dir):
    version_name = find_neoforge_version(client_dir)
    if not version_name:
        raise Exception("Версия с Neoforge не найдена. Установите её через лаунчер.")

    memory = config.get("memory", "auto")
    if memory == "auto":
        memory = "6048M"

    options = {
        "username": config.get("username"),
        "uuid": config.get("uuid"),
        "token": config.get("access_token"),
        "jvm_args": [f"-Xmx{memory}", f"-Xms{memory}"],
        "game_directory": client_dir,
        "executable_path": "javaw"
    }

    command = mll.command.get_minecraft_command(version_name, client_dir, options)
    subprocess.Popen(command, cwd=client_dir)