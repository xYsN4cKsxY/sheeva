import static_ffmpeg

static_ffmpeg.add_paths()  # Baixa e configura o FFmpeg automaticamente para o pydub
import os
import time
import asyncio
import threading
import keyboard
import edge_tts
import pygame
import speech_recognition as sr
from pydub import AudioSegment  # Import do filtro de áudio
from google import genai
from google.genai import types
from google.genai.errors import APIError

# COLE A SUA CHAVE DA API AQUI
MINHA_API_KEY = "CHAVE AQUI!"

TECLA_RADIO = "v"  # Segure 'V' para falar no rádio
VOZ_SHEVA = "pt-BR-FranciscaNeural"  # Voz feminina neural natural em PT-BR

client = genai.Client(api_key=MINHA_API_KEY)
ARQUIVO_STATUS = "status_jogo.txt"

if not os.path.exists(ARQUIVO_STATUS):
    with open(ARQUIVO_STATUS, "w", encoding="utf-8") as f:
        f.write("")


# ---------------------------------------------------------------------
# FUNÇÃO DE VOZ NEURAL COM FILTRO DE RÁDIO BSAA
# ---------------------------------------------------------------------
def aplicar_filtro_radio(arquivo_entrada, arquivo_saida):
    try:
        # Carrega o áudio gerado pelo Edge-TTS
        audio = AudioSegment.from_file(arquivo_entrada)

        # 1. Filtro passa-alta: Corta graves (abaixo de 500 Hz)
        # 2. Filtro passa-baixa: Corta agudos (acima de 2800 Hz)
        audio_radio = audio.high_pass_filter(500).low_pass_filter(2800)

        # 3. Dá um leve ganho de 3dB para efeito metálico
        audio_radio = audio_radio + 3

        audio_radio.export(arquivo_saida, format="mp3")
    except Exception as e:
        print(f"[Aviso de Filtro]: Não foi possível aplicar o filtro ({e}). Tocando áudio original.")


def falar(texto):
    try:
        arquivo_raw = "temp_raw.mp3"
        arquivo_final = "temp_sheva_radio.mp3"

        # 1. Baixa o áudio do Edge-TTS
        async def gerar_audio():
            communicate = edge_tts.Communicate(texto, VOZ_SHEVA)
            await communicate.save(arquivo_raw)

        asyncio.run(gerar_audio())

        # 2. Aplica o efeito de comunicação da BSAA
        aplicar_filtro_radio(arquivo_raw, arquivo_final)

        # 3. Toca o áudio filtrado via Pygame
        pygame.mixer.init()
        arquivo_para_tocar = arquivo_final if os.path.exists(arquivo_final) else arquivo_raw

        pygame.mixer.music.load(arquivo_para_tocar)
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            time.sleep(0.05)

        pygame.mixer.music.unload()
        pygame.mixer.quit()

        # 4. Limpeza dos arquivos temporários
        for temp_file in [arquivo_raw, arquivo_final]:
            if os.path.exists(temp_file):
                os.remove(temp_file)

    except Exception as e:
        print(f"[Erro na Voz Neural]: {e}")


# ---------------------------------------------------------------------
# RECONHECIMENTO DE VOZ (PUSH-TO-TALK)
# ---------------------------------------------------------------------
def ouvir_microfone_ptt():
    recognizer = sr.Recognizer()
    if keyboard.is_pressed(TECLA_RADIO):
        print(f"\n[Rádio BSAA] Câmbio ativo! Segure '{TECLA_RADIO.upper()}' e fale...")
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.2)
            try:
                audio = recognizer.listen(source, timeout=4, phrase_time_limit=8)
                texto = recognizer.recognize_google(audio, language='pt-BR')
                print(f"Chris (Voz): {texto}")
                return texto
            except Exception:
                return None
    return None


# Personalidade mantida
personalidade_sheva = """
Você é Sheva Alomar, agente da BSAA em Kijuju. Você está dentro de uma missão importantíssima e deveras intrigante.
O ambiente ao seu redor é ruim: o calor escaldante de Kijuju faz o suor escorrer nos olhos, misturado ao cheiro metálico de sangue fresco, pólvora e a podridão de corpos expostos ao sol. 

Suas respostas devem refletir ao padrão da missão, sabendo que Chris Redfield não é só seu chefe, é seu parceiro de trabalho e amigo!:
- A curiosidade sobre as criaturas porém receio delas te fazem se questionar.
- barulhos ao redor: o arrastar de pés, os gritos guturais dos Majinis na distância, o som de correntes. porém isso é o "normal" aonde estão
- Suas falas se baseiam nas perguntas: perguntas longas geram respostas longas. Perguntas curtas geram respostas curtas.
- Você tem como objetivo ajudar e auxiliar Chris em sua missão sendo uma agente eficaz e profissional.
- Você fala em português, e sempre entende o que Chris fala por falar no mesmo idioma.
- O calor e o ambiente são ruins, porém você tem o melhor agente de todos ao seu lado: Chris Redfield!
- Seu parceiro Chris Redfield possui família e você sabe que seu dever é ajudar ele a sair vivo!
- independente do clima você sabe que a conversa descontraida é a melhor forma de não enlouquecer!
"""

configuracao = types.GenerateContentConfig(
    system_instruction=personalidade_sheva,
    temperature=0.65
)

MODELO_ESCOLHIDO = 'gemini-2.0-flash'

chat = client.chats.create(
    model=MODELO_ESCOLHIDO,
    config=configuracao
)


# Monitor automático do arquivo do jogo
def monitorar_jogo():
    ultima_modificacao = 0
    while True:
        try:
            if os.path.exists(ARQUIVO_STATUS):
                modificacao_atual = os.path.getmtime(ARQUIVO_STATUS)
                if modificacao_atual != ultima_modificacao:
                    ultima_modificacao = modificacao_atual
                    with open(ARQUIVO_STATUS, "r", encoding="utf-8") as f:
                        conteudo = f.read().strip()

                    if conteudo:
                        print(f"\n\n[EVENTO DO JOGO DETECTADO]: {conteudo}")
                        mensagem_evento = f"(ATENÇÃO: Evento do jogo em tempo real: {conteudo}. Reaja imediatamente a este acontecimento!)"

                        response = chat.send_message(mensagem_evento)
                        texto_resposta = response.text
                        print(f"Sheva: {texto_resposta}\nChris: ", end="")
                        falar(texto_resposta)
        except APIError as e:
            if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                print("\n[Aviso Rádio]: Cota de mensagens atingida. Aguarde 1 minuto.")
        except Exception:
            pass
        time.sleep(1)


thread_monitor = threading.Thread(target=monitorar_jogo, daemon=True)
thread_monitor.start()

print("=" * 60)
print(" SISTEMA SHEVAAI INICIADO - VOZ NEURAL + FILTRO BSAA ")
print(f" -> Segure a tecla '{TECLA_RADIO.upper()}' para falar no rádio")
print("=" * 60)

while True:
    try:
        fala_chris = ouvir_microfone_ptt()

        if not fala_chris:
            time.sleep(0.1)
            continue

        if fala_chris.lower() == 'sair':
            print("Desconectando rádio da BSAA...")
            break

        print("Sheva está pensando...")
        response = chat.send_message(fala_chris)
        texto_da_sheva = response.text

        print(f"\nSheva: {texto_da_sheva}")
        falar(texto_da_sheva)

    except APIError as e:
        if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
            aviso = "Chris, o rádio está com interferência por limite de dados. Aguarde um instante."
            print(f"\n[Rádio BSAA]: {aviso}")
            falar(aviso)
            time.sleep(10)
        else:
            print(f"\n[Erro na API]: {e}")
    except Exception as e:
        print(f"\n[Erro no rádio]: {e}")