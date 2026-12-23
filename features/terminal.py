import subprocess

COMMANDS = {
    "espace disque": "df -h",
    "mémoire": "free -h",
    "utilisateur": "whoami",
    "mon ip": "hostname -I",
    "ip": "hostname -I",
    "date système": "date"
}


def get_distro():
    try:
        with open("/etc/os-release") as f:
            for ligne in f:
                if ligne.startswith("ID="):
                    return ligne.split("=")[1].strip().strip('"')
    except:
        return "unknown"
DISTRO = get_distro()
if DISTRO in ["ububntu", "debian", "linuxmint", "lubuntu"]:
    COMMANDS.update({
        "mises à jour": "apt list --upgradable 2>/dev/null | head -10",
        "paquets installés": "dpkg -l | wc -l"
    })


def run_command(command):
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    return result.stdout or "Commande exécutée"


def process_terminal_command(text):
    if "exécute" in text.lower() or "execute" in text.lower() or "exécuter" in text.lower() or "executer" in text.lower():
        cmd_said = text.lower().replace("exécuter", "").replace("executer", "").replace("exécute", "").replace("execute", "").strip()

        if cmd_said in COMMANDS:
            result = run_command(COMMANDS[cmd_said])
            return f"Résultat :\n{result}"
        else:
            return f"Commande non autorisée."

    return None