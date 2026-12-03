import signal
import sys


def _exit_on_term(signum, frame):
    raise SystemExit(0)


def main():
    if len(sys.argv) != 2:
        return 64

    mode = sys.argv[1]
    if mode == "crash":
        print("READY", flush=True)
        return 23

    if mode == "cooperative":
        signal.signal(signal.SIGTERM, _exit_on_term)
    elif mode == "ignore_term":
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
    else:
        return 64

    print("READY", flush=True)
    while True:
        signal.pause()


if __name__ == "__main__":
    sys.exit(main())
