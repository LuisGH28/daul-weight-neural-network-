import os
import sys

def run_server():
    os.system(
        "PYTHONPATH=. python3 src/interfaces/http/server.py "
        "--train data/optdigits.tra "
        "--test data/optdigits.tes "
        "--generations 50 "
        "--pop-size 100 "
        "--max-epochs 500"
    )

def run_cli():
    os.system(
        "PYTHONPATH=. python3 src/interfaces/cli/bullinaria_neuroevo_live.py "
        "--train data/optdigits.tra "
        "--test data/optdigits.tes "
        "--generations 10 "
        "--pop-size 20 "
        "--max-epochs 50"
    )


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso:")
        print("  python run.py server")
        print("  python run.py cli")
        sys.exit(1)

    mode = sys.argv[1]

    if mode == "server":
        run_server()
    elif mode == "cli":
        run_cli()
    else:
        print(f"Modo desconocido: {mode}")