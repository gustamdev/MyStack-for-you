"""Para o servidor do painel de fluxo (flow/server.py) desta máquina, se estiver no ar."""
import os, signal, sys, time

D = os.path.dirname(os.path.abspath(__file__))
PORT = int(os.environ.get('FLOW_PORT', 47831))
PIDFILE = os.path.join(D, f'server.{PORT}.pid')


def main():
    try:
        pid = int(open(PIDFILE).read().strip())
    except (OSError, ValueError):
        print(f'Painel de fluxo não está no ar (porta {PORT}).')
        return
    try:
        os.kill(pid, signal.SIGTERM)
        for _ in range(20):
            time.sleep(0.1)
            try:
                os.kill(pid, 0)
            except OSError:
                break
    except OSError:
        pass
    try:
        os.remove(PIDFILE)
    except OSError:
        pass
    print(f'Painel de fluxo parado (porta {PORT}).')


if __name__ == '__main__':
    main()
    sys.exit(0)
