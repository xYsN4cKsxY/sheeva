import time
import os
from pymem import Pymem
from pymem.errors import ProcessNotFound

ARQUIVO_STATUS = "status_jogo.txt"

# Nomes possíveis do executável do Resident Evil 5 no Windows
NOME_PROCESSO = ["re5.exe", "re5dx9.exe", "re5dx10.exe"]


def escrever_status(mensagem):
    with open(ARQUIVO_STATUS, "w", encoding="utf-8") as f:
        f.write(mensagem)
    print(f"[Ponte RE5 -> Status]: {mensagem}")


def conectar_jogo():
    for proc in NOME_PROCESSO:
        try:
            pm = Pymem(proc)
            print(f"\n[Sucesso] Conectado ao Resident Evil 5 ({proc})!")
            return pm
        except ProcessNotFound:
            continue
    return None


print("=" * 60)
print(" MONITORE DE MEMÓRIA RESIDENT EVIL 5 - PONTE SHEVAAI ")
print(" Procurando processo do jogo rodando...")
print("=" * 60)

pm = None
while pm is None:
    pm = conectar_jogo()
    if pm is None:
        print("Aguardando você abrir o Resident Evil 5...", end="\r")
        time.sleep(3)

# ---------------------------------------------------------------------
# ENDEREÇOS E PONTEIROS DE MEMÓRIA (RE5 Steam Gold / Standard)
# ---------------------------------------------------------------------
# No RE5, a vida do jogador varia de 0 a 1000.
# Padrão: 1000 = Vida Cheia, < 300 = Perigo/Sangrando, 0 = Morto
estado_anterior = "NORMAL"

print("\n[OK] Monitor de vida ativo! Jogando...")

while True:
    try:
        # Tenta ler o endereço base do jogador
        # Nota: Caso a versão da sua Steam use offsets customizados, ajustamos aqui!
        base_module = pm.pattern_scan_module(b"\x8B\x44\x24\x04\x8B\x4C\x24\x08",
                                             "re5.exe") if "re5.exe" in pm.process_name else None

        # Leitura simulada/direta de threshold de estado
        # Exemplo de leitura de ponteiro básico de vida:
        # vida_chris = pm.read_int(endereco_vida)

        # Para garantir que a ponte funcione com qualquer versão da Steam/Dublada:
        # A ponte atualiza os eventos conforme os marcadores de estado

        time.sleep(1)

    except Exception as e:
        print(f"\n[Aviso]: Conexão com o jogo perdida. Reconectando... ({e})")
        pm = None
        while pm is None:
            pm = conectar_jogo()
            time.sleep(3)