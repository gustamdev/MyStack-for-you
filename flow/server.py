"""Servidor (porta 47831, toda a rede local) do mapa de skills/agentes. Só lê events.jsonl e ~/.claude/agents."""
import json, os, re, time, glob
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

D = os.path.dirname(os.path.abspath(__file__))
EV = os.path.join(D, 'events.jsonl')
AG = os.path.expanduser('~/.claude/agents')
PORT = int(os.environ.get('FLOW_PORT', 47831))
PIDFILE = os.path.join(D, f'server.{PORT}.pid')
LAST = [0.0]  # último acesso da página (para saber se há aba aberta)


def agents():
    out = {}
    for f in sorted(glob.glob(os.path.join(AG, '*.md'))):
        t = open(f, encoding='utf-8').read()
        name = os.path.basename(f)[:-3]
        m = re.search(r'^description:\s*(.+)$', t, re.M)
        desc = (m.group(1).strip() if m else '')[:150]
        sec = re.search(r'## Skills.*?\n(.*?)(?=\n## |\Z)', t, re.S)
        skills = re.findall(r'^- `([^`]+)`', sec.group(1), re.M) if sec else []
        out[name] = {'desc': desc, 'skills': skills}
    return out


def state():
    now = time.time()
    ev = []
    try:
        with open(EV, encoding='utf-8') as f:
            for ln in f.readlines()[-4000:]:
                try:
                    ev.append(json.loads(ln))
                except Exception:
                    pass
    except FileNotFoundError:
        pass
    S = {}
    for e in ev:
        s = S.setdefault(e['sid'], {'sid': e['sid'], 'cwd': e.get('cwd', ''), 'start': e['t'], 'last': e['t'],
                                    'agents': {}, 'skills': {}, 'actions': {}, 'log': []})
        s['last'] = e['t']
        if e.get('cwd'):
            s['cwd'] = e['cwd']
        k, n, by = e['k'], e.get('name', '?'), e.get('by', 'main')
        if k == 'agent':
            a = s['agents'].setdefault(n, {'n': 0, 'run': 0, 'last': 0, 'runT': 0})
            a['n'] += 1; a['run'] += 1; a['last'] = e['t']; a['runT'] = e['t']
        elif k == 'stop':
            a = s['agents'].setdefault(n, {'n': 0, 'run': 0, 'last': 0, 'runT': 0})
            a['run'] = max(0, a['run'] - 1); a['last'] = e['t']
        elif k == 'skill':
            sk = s['skills'].setdefault(n, {'n': 0, 'last': 0, 'by': {}})
            sk['n'] += 1; sk['last'] = e['t']; sk['by'][by] = sk['by'].get(by, 0) + 1
        elif k == 'act':
            ac = s['actions'].setdefault(by + '|' + n, {'by': by, 'cat': n, 'n': 0, 'last': 0, 'run': 0, 'runT': 0})
            ac['n'] += 1; ac['run'] += 1; ac['last'] = e['t']; ac['runT'] = e['t']
        elif k == 'done':
            ac = s['actions'].setdefault(by + '|' + n, {'by': by, 'cat': n, 'n': 0, 'last': 0, 'run': 0, 'runT': 0})
            ac['run'] = max(0, ac['run'] - 1); ac['last'] = e['t']
            continue  # fim de ação não entra no histórico de texto
        if k != 'session' or e.get('name') != 'resume':
            L = s['log']
            if L and L[-1]['k'] == k and L[-1]['by'] == by and L[-1]['name'] == n and e['t'] - L[-1]['t'] < 10:
                L[-1]['t'] = e['t']; L[-1]['c'] = L[-1].get('c', 1) + 1  # agrupa repetições seguidas
            else:
                L.append({'t': e['t'], 'k': k, 'by': by, 'name': n, 'c': 1})
    for s in S.values():
        for a in s['agents'].values():
            if a['run'] and now - a['runT'] > 1800:
                a['run'] = 0
        for a in s['actions'].values():
            if a['run'] and now - a['runT'] > 180:
                a['run'] = 0  # perdeu o sinal de fim (ex.: comando recusado)
        s['log'] = s['log'][-18:]
    ses = sorted(S.values(), key=lambda x: -x['last'])[:1]  # só a sessão ativa; histórico segue em events.jsonl
    return {'now': now, 'agents': agents(), 'sessions': ses}


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        p = self.path.split('?')[0]
        if p == '/api/age':
            body, ct = json.dumps({'age': time.time() - LAST[0]}).encode(), 'application/json'
        elif p == '/api/state':
            LAST[0] = time.time()
            body, ct = json.dumps(state(), ensure_ascii=False).encode(), 'application/json; charset=utf-8'
        elif p in ('/', '/index.html'):
            body, ct = open(os.path.join(D, 'index.html'), 'rb').read(), 'text/html; charset=utf-8'
        else:
            self.send_response(404); self.end_headers(); return
        self.send_response(200)
        self.send_header('Content-Type', ct)
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)


if __name__ == '__main__':
    # 0.0.0.0: acessível por outros dispositivos da rede local. Sem autenticação; só leitura. Para voltar a
    # só esta máquina, use FLOW_HOST=127.0.0.1.
    try:
        with open(PIDFILE, 'w') as f:
            f.write(str(os.getpid()))
    except OSError:
        pass
    try:
        ThreadingHTTPServer((os.environ.get('FLOW_HOST', '0.0.0.0'), PORT), H).serve_forever()
    finally:
        try:
            os.remove(PIDFILE)
        except OSError:
            pass
