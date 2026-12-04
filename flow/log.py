"""Hook silencioso: grava eventos de skill/agente/ação em events.jsonl. Nunca imprime nada (0 tokens).

Privacidade: de comandos e arquivos só grava a CATEGORIA da ação (ex.: "push", "explorar").
Nunca grava o comando, argumentos, caminhos nem conteúdo.
"""
import sys, json, os, re, time

D = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(D, 'events.jsonl')

EXPLORE = {'ls', 'dir', 'cat', 'type', 'head', 'tail', 'grep', 'rg', 'find', 'tree', 'wc', 'stat', 'file', 'du',
           'pwd', 'which', 'where', 'echo', 'sed', 'awk', 'sort', 'jq', 'less', 'more', 'get-childitem',
           'get-content', 'select-string'}
DB = {'psql', 'mysql', 'mariadb', 'sqlite3', 'sqlcmd', 'mongosh', 'redis-cli', 'bq', 'snowsql', 'duckdb',
      'pg_dump', 'pg_restore', 'alembic'}
DEPLOY = {'vercel', 'railway', 'flyctl', 'fly', 'netlify', 'wrangler', 'terraform', 'kubectl', 'helm', 'pulumi', 'cdk'}
TEST = {'pytest', 'jest', 'vitest', 'mocha', 'tox'}
FILEOPS = {'mv', 'cp', 'rm', 'mkdir', 'touch', 'chmod', 'ln', 'rmdir', 'del', 'copy', 'move', 'ren', 'new-item'}
PKG = ('npm', 'pnpm', 'yarn', 'bun')


def bash_cat(cmd):
    c = (cmd or '').strip()
    segs = [s.strip() for s in re.split(r'&&|\|\||;|\n', c) if s.strip()]
    segs = [s for s in segs if not re.match(r'^(cd|pushd|set|export)\b', s) and not re.match(r'^[A-Za-z_]\w*=\S*$', s)]
    s = segs[0] if segs else c
    s = re.sub(r'^(?:[A-Za-z_]\w*=\S*\s+)+', '', s)  # VAR=x cmd
    s = re.sub(r'^(?:sudo|time|env|nohup|uv run|poetry run|npx|pnpm exec|python3? -m|py -3? ?-m)\s+', '', s)
    t = s.split()
    t0 = os.path.basename(t[0]).lower().replace('.exe', '') if t else ''
    t1 = t[1].lower() if len(t) > 1 else ''
    t2 = t[2].lower() if len(t) > 2 else ''
    if t0 == 'git':
        if t1 == 'push':
            return 'push'
        if t1 == 'commit':
            return 'commit'
        if t1 in ('pull', 'fetch', 'clone'):
            return 'pull/clone'
        if t1 in ('checkout', 'switch', 'branch', 'merge', 'rebase', 'stash', 'reset', 'tag', 'worktree'):
            return 'branch/merge'
        return 'git (leitura)'
    if t0 == 'gh':
        return 'github'
    if t0 in DB:
        return 'banco/SQL'
    if t0 in DEPLOY or (t0 == 'docker' and (t1 == 'push' or t2 == 'up' or t1 == 'stack')) or \
            (t0 == 'docker-compose' and t1 == 'up') or (t0 == 'databricks' and 'deploy' in t[1:3]):
        return 'deploy/infra'
    if t0 in ('docker', 'docker-compose'):
        return 'docker'
    if t0 in TEST or (t0 in PKG and 'test' in t[1:3]) or (t0 in ('go', 'cargo') and t1 == 'test'):
        return 'testes'
    if t0 in PKG + ('pip', 'pip3', 'uv', 'poetry', 'brew', 'apt', 'apt-get', 'winget', 'choco') \
            and t1 in ('install', 'i', 'add', 'sync', 'ci'):
        return 'instalar'
    if (t0 in PKG and 'build' in t[1:3]) or (t0 in ('tsc', 'vite') and t1 == 'build'):
        return 'build'
    if t0 in ('uvicorn', 'flask', 'gunicorn', 'next') or (t0 in PKG and (t1 in ('dev', 'start') or t2 in ('dev', 'start'))):
        return 'servidor'
    if t0 in EXPLORE:
        return 'explorar'
    if t0 in FILEOPS:
        return 'arquivos'
    if t0 in ('curl', 'wget', 'invoke-webrequest', 'invoke-restmethod'):
        return 'rede'
    if t0 in ('python', 'python3', 'py', 'node', 'deno', 'ruby', 'java'):
        return 'script'
    if t0 in ('open', 'start', 'xdg-open'):
        return 'abrir'
    return 'shell'


ACT = {'Read': 'explorar', 'Grep': 'explorar', 'Glob': 'explorar', 'Edit': 'editar', 'NotebookEdit': 'editar',
       'Write': 'escrever', 'WebSearch': 'web', 'WebFetch': 'web'}


def act_name(tn, ti):
    if tn in ('Bash', 'PowerShell'):
        return bash_cat(ti.get('command', ''))
    if tn in ACT:
        return ACT[tn]
    if tn.startswith('mcp__'):
        return 'mcp'
    return None


def record(h):
    ev = h.get('hook_event_name', '')
    ti = h.get('tool_input') or {}
    tn = h.get('tool_name', '')
    # só o nome da pasta do projeto (não o caminho completo): o cabeçalho deste
    # arquivo promete nunca gravar caminhos.
    cwd = os.path.basename(os.path.normpath(h.get('cwd', ''))) if h.get('cwd') else ''
    rec = {'t': round(time.time(), 2), 'sid': h.get('session_id', '?'),
           'cwd': cwd, 'by': h.get('agent_type') or 'main'}
    if ev == 'SessionStart':
        rec['k'] = 'session'
        rec['name'] = h.get('source', 'startup')
    elif ev == 'SubagentStop':
        if not h.get('agent_type'):
            return  # agente interno sem nome: ignora
        rec['k'] = 'stop'
        rec['name'] = h['agent_type']
    elif ev in ('PostToolUse', 'PostToolUseFailure'):
        n = act_name(tn, ti)
        if not n:
            return  # só ações; skill e agente têm sinais próprios
        rec['k'] = 'done'
        rec['name'] = n
    elif tn == 'Skill':
        rec['k'] = 'skill'
        rec['name'] = str(ti.get('skill') or ti.get('name') or '?').lstrip('/')
    elif tn in ('Agent', 'Task'):
        rec['k'] = 'agent'
        rec['name'] = ti.get('subagent_type') or 'general-purpose'
    else:
        n = act_name(tn, ti)
        if not n:
            return
        rec['k'] = 'act'
        rec['name'] = n
    try:
        if os.path.exists(F) and os.path.getsize(F) > 1_500_000:
            with open(F, encoding='utf-8') as f:
                keep = f.readlines()[-1500:]
            with open(F, 'w', encoding='utf-8') as f:
                f.writelines(keep)
        with open(F, 'a', encoding='utf-8') as f:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
    except Exception:
        pass


if __name__ == '__main__':
    try:
        record(json.load(sys.stdin))
    except Exception:
        pass
