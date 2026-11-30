import re, subprocess

sql = open(r"C:\Users\Aprendiz\Desktop\elite_games.txt", encoding="utf-8").read()
sql = re.sub(r",?\r?\n\s*super_admin_slot[^\n]*", "", sql)
sql = re.sub(r",?\r?\n\s*UNIQUE KEY uq_users_single_super_admin[^\n]*", "", sql)

def limpiar_insert_users(match):
    linea = match.group(0)
    linea = re.sub(r",(NULL|1)(\s*[),])", r"\2", linea)
    return linea

sql = re.sub(r"^INSERT INTO users VALUES .*$", limpiar_insert_users, sql, flags=re.MULTILINE)

out_path = r"C:\Users\Aprendiz\Desktop\elite_games_clean.sql"
open(out_path, "w", encoding="utf-8").write(sql)

mysql_exe = r"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe"
cmd = f'"{mysql_exe}" -u root --default-character-set=utf8mb4 < "{out_path}"'
res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
print("EXIT CODE:", res.returncode)
if res.stdout: print("STDOUT:", res.stdout)
if res.stderr: print("STDERR:", res.stderr)
