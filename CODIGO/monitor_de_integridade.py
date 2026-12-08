import argparse
import hashlib
import json
import os
import sys
from datetime import datetime
from pathlib import Path

DIRETORIO_MONITORADO = r"...\CAMINHO DA PASTA MONITORADA"
ARQUIVO_BASELINE = "baseline.json"
ARQUIVO_LOG = "alertas.log"


def calcular_sha256(caminho):
    sha256 = hashlib.sha256()
    try:
        with open(caminho, "rb") as arquivo:
            while bloco := arquivo.read(65536):
                sha256.update(bloco)
    except OSError as erro:
        print(f"[AVISO] Não foi possível ler '{caminho}': {erro}", file=sys.stderr)
        return None
    return sha256.hexdigest()


def ler_estado(diretorio, ignorados):
    arquivos = {}
    pastas = []
    for raiz, subpastas, nomes in os.walk(diretorio):
        for nome in subpastas:
            pastas.append((Path(raiz) / nome).relative_to(diretorio).as_posix())
        for nome in nomes:
            caminho = Path(raiz) / nome
            if nome.startswith("~$") or caminho.resolve() in ignorados:
                continue
            sha256 = calcular_sha256(caminho)
            if sha256:
                arquivos[caminho.relative_to(diretorio).as_posix()] = sha256
    return arquivos, sorted(pastas)


def gerar_baseline(diretorio, arquivo_baseline, ignorados):
    arquivos, pastas = ler_estado(diretorio, ignorados)
    with open(arquivo_baseline, "w", encoding="utf-8") as arquivo:
        json.dump({"arquivos": arquivos, "pastas": pastas}, arquivo, indent=4, ensure_ascii=False, sort_keys=True)
    print(f"Baseline gerada: {len(arquivos)} arquivo(s) e {len(pastas)} pasta(s).")


def verificar(diretorio, arquivo_baseline, arquivo_log, ignorados):
    if not Path(arquivo_baseline).exists():
        print("[ERRO] Baseline não encontrada. Execute o comando 'init' primeiro.", file=sys.stderr)
        sys.exit(1)

    with open(arquivo_baseline, "r", encoding="utf-8") as arquivo:
        baseline = json.load(arquivo)

    arquivos_baseline = baseline["arquivos"]
    pastas_baseline = set(baseline["pastas"])
    arquivos_atuais, pastas_atuais = ler_estado(diretorio, ignorados)

    alertas = []
    for pasta in sorted(set(pastas_atuais) - pastas_baseline):
        alertas.append(f"[ALERTA] Nova pasta criada: {pasta}")
    for pasta in sorted(pastas_baseline - set(pastas_atuais)):
        alertas.append(f"[ALERTA] Pasta apagada: {pasta}")
    for caminho, sha256 in sorted(arquivos_atuais.items()):
        if caminho not in arquivos_baseline:
            alertas.append(f"[ALERTA] Novo arquivo criado: {caminho}")
        elif arquivos_baseline[caminho] != sha256:
            alertas.append(f"[ALERTA] Arquivo modificado: {caminho}")
    for caminho in sorted(arquivos_baseline):
        if caminho not in arquivos_atuais:
            alertas.append(f"[ALERTA] Arquivo apagado: {caminho}")

    if not alertas:
        print("Nenhuma alteração detectada.")
        return

    data_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(arquivo_log, "a", encoding="utf-8") as arquivo:
        for alerta in alertas:
            print(alerta)
            arquivo.write(f"[{data_hora}] {alerta}\n")
    print(f"\n{len(alertas)} alteração(ões) detectada(s).")
    sys.exit(2)


def main():
    analisador = argparse.ArgumentParser(description="Monitor de integridade de arquivos (SHA-256).")
    analisador.add_argument("acao", nargs="?", choices=["init", "check"], default="check")
    analisador.add_argument("-d", "--dir", default=DIRETORIO_MONITORADO)
    analisador.add_argument("-b", "--baseline", default=ARQUIVO_BASELINE)
    analisador.add_argument("-l", "--log", default=ARQUIVO_LOG)
    argumentos = analisador.parse_args()

    diretorio = Path(argumentos.dir)
    if not diretorio.is_dir():
        print(f"[ERRO] Diretório '{diretorio}' não encontrado.", file=sys.stderr)
        sys.exit(1)

    diretorio = diretorio.resolve()
    ignorados = {Path(argumentos.baseline).resolve(), Path(argumentos.log).resolve()}

    if argumentos.acao == "init":
        gerar_baseline(diretorio, argumentos.baseline, ignorados)
    else:
        verificar(diretorio, argumentos.baseline, argumentos.log, ignorados)


if __name__ == "__main__":
    main()
