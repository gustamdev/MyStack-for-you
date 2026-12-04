"""Hook SessionStart: registra a sessão, sobe o servidor do mapa de fluxo (se não estiver no ar) e
pede pra abrir a página só quando o servidor acabou de subir. Não imprime nada além disso (0 tokens)."""
import sys, os, json, socket, subprocess, time

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
PORT = int(os.environ.get('FLOW_PORT', 47831))
URL = f'http://127.0.0.1:{PORT}/'
AUTO_OFF_FLAG = os.path.join(D, '.auto_open_off')


def up():
    try:
        socket.create_connection(('127.0.0.1', PORT), 0.2).close()
        return True
    except OSError:
        return False


try:
    import log
    try:
        log.record(json.load(sys.stdin))
    except Exception:
        pass
    fresh = False
    if not up():
        kw = {}
        if os.name == 'nt':  # Windows: processo separado, sem janela
            kw['creationflags'] = 0x00000008 | 0x00000200 | 0x08000000
        else:
            kw['start_new_session'] = True
        env = dict(os.environ, FLOW_PORT=str(PORT))
        subprocess.Popen([sys.executable, os.path.join(D, 'server.py')], cwd=D, env=env,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **kw)
        for _ in range(20):
            if up():
                break
            time.sleep(0.1)
        fresh = True
    need_open = fresh
    if not fresh:
        try:
            import urllib.request
            age = json.load(urllib.request.urlopen(URL + 'api/age', timeout=1))['age']
            need_open = age > 8  # nenhuma aba do mapa aberta
        except Exception:
            need_open = False
    if up() and need_open and not os.environ.get('FLOW_NO_OPEN') and not os.path.exists(AUTO_OFF_FLAG):
        # Hook não controla o painel do app; pede ao Claude (1 linha, só quando o mapa não está aberto).
        print('[mystack-flow] Mapa de fluxo de agentes no ar em ' + URL +
              '. Avise em 1 frase e abra no painel Browser do app (preview_start com url) '
              'junto da sua primeira chamada de ferramenta.')
except Exception:
    pass
sys.exit(0)
