from getpass import getpass
from pathlib import Path
from urllib.parse import quote
import pymysql
import secrets

def main():
    root = Path(__file__).resolve().parent
    if (root / '.env').exists():
        if input('Substituir configuracao existente? [s/N] ').lower() != 's': return
    user = input('Usuario administrador MySQL [root]: ').strip() or 'root'
    password = getpass('Senha MySQL (nao aparece ao digitar): ')
    try:
        with pymysql.connect(host='127.0.0.1', user=user, password=password, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute('CREATE DATABASE IF NOT EXISTS aether CHARACTER SET utf8mb4')
                appuser = 'aether_' + secrets.token_hex(5)
                apppass = secrets.token_urlsafe(32)
                cur.execute("CREATE USER %s@'localhost' IDENTIFIED BY %s", (appuser, apppass))
                cur.execute("GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, INDEX, REFERENCES, ALTER ON aether.* TO %s@'localhost'", (appuser,))
        with pymysql.connect(host='127.0.0.1', user=appuser, password=apppass, database='aether'): pass
        (root / '.env').write_text(f'DATABASE_URL=mysql+pymysql://{appuser}:{quote(apppass,safe="")}@127.0.0.1:3306/aether\nCOOKIE_SECURE=0\n', encoding='utf-8')
        print('Configuracao concluida.')
    except pymysql.MySQLError as exc:
        print('MySQL recusou a configuracao:', exc)
        print('Confirme a senha do administrador e se o MySQL esta ativo. Nenhuma senha foi redefinida.')
        raise SystemExit(1)
if __name__ == '__main__': main()
