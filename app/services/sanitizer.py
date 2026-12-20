import re

bad = ["/", "\\", ",", ";", ":"]


def sanitizeFilePath(name: str):
    temp = re.sub(r"[/\,;]:", "", name)
    return temp
