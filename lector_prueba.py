import re

ANSI_ESCAPE= re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])|\^\[\[[0-9;?]*[A-Za-z]|\^\[\[\?[0-9]+[hl]|\^\[|\^H|\^M')
HOST_TOKEN = "sandy@sandycunachi"

comandos = []
actual = None

with open("session.txt", "r", encoding="utf-8", errors="replace") as f:
    for linea in f:
        limpia = ANSI_ESCAPE.sub("", linea).replace("\r", "").rstrip("\n")
        if limpia.startswith("Script started on") or limpia.startswith("Script done on"):
            continue
        if HOST_TOKEN in limpia and "$" in  limpia:
            if actual is not None:
                comandos.append(actual)
            cmd  = limpia.split("$ ",1)[1].strip()
            actual = {"comando": cmd, "salida": []}
        elif actual is not None:
            actual["salida"].append(limpia)

if actual is not None and actual["comando"] != "exit":
    comandos.append(actual)

print(f"Total comandos detectados: {len(comandos)}\n")
for i, item in enumerate(comandos, start=1):
    print(f"-- Comando {i}: {item['comando']} ---")
    salida_limpia = [x for x in item["salida"] if x.strip() != ""]
    print("\n".join(salida_limpia)if salida_limpia  else "(Sin salida)")
