import numpy as np
from scipy.io.wavfile import write
from scipy.signal import lfilter, butter

# --- CONFIGURAÇÕES DA ENGINE ---
SAMPLE_RATE = 44100
PITCH = 110 # Voz grave, imponente

# --- FUNÇÕES GERADORAS (OS ORGÃOS) ---

def generate_sawtooth(freq, duration):
    """ O som das cordas vocais (Vogais) """
    t = np.linspace(0, duration, int(SAMPLE_RATE * duration), endpoint=False)
    # Onda dente de serra rica em harmônicos
    return 0.5 * (1 - 2 * (freq * t % 1))

def generate_noise(duration):
    """ O som de ar vazando (Para o 'S') """
    return np.random.uniform(-0.1, 0.1, int(SAMPLE_RATE * duration))

def generate_silence(duration):
    """ O som da boca fechada (Para T, P, B, G) """
    return np.zeros(int(SAMPLE_RATE * duration))

def apply_formant_filter(sound, f1, f2):
    """ A boca moldando o som """
    if len(sound) == 0: return sound
    
    # Largura de banda fixa (ressonância)
    bw = 100 
    
    def get_coeffs(f, bw):
        r = np.exp(-np.pi * bw / SAMPLE_RATE)
        theta = 2 * np.pi * f / SAMPLE_RATE
        a = [1, -2 * r * np.cos(theta), r * r]
        b = [1 - r] 
        return b, a

    b1, a1 = get_coeffs(f1, bw)
    filtered = lfilter(b1, a1, sound)
    
    b2, a2 = get_coeffs(f2, bw)
    filtered = lfilter(b2, a2, filtered)
    
    return filtered

# --- DICIONÁRIO DE FONEMAS (A RECEITA) ---
# F1 e F2 são as "posições da boca"
VOGAIS = {
    'a':  (700, 1200),
    'e':  (400, 2000), # E fechado (dE)
    'eh': (550, 1800), # É aberto (bEtinhas, gAp)
    'i':  (300, 2500),
    'o':  (400, 800),  # O fechado (tOma, tOdos)
    'u':  (300, 800),
    'nh': (250, 2000), # Som nasal anasalado
}

# --- O ROTEIRO DA FALA ---
# A frase: "TO - MA - GAP - TO - DOS - OS - BE - TI - NHAS"
# Estrutura: (TIPO, VALOR, DURAÇÃO_SEGUNDOS)
# TIPO: 'v' (vogal), 's' (stop/pausa p/ consoante dura), 'n' (noise/chiado)

# --- O ROTEIRO DA FALA V2 (Mais Fluido e Rápido) ---
# Diminuí os silêncios ('s') drasticamente para 0.02s (20ms)
# Isso junta as consoantes nas vogais.

roteiro = [
    # TO
    ('s', 0, 0.02),     # T (Bem curto)
    ('v', 'o', 0.12),   # O
    
    # MA
    ('v', 'nh', 0.05),  # M (Rápido)
    ('v', 'a', 0.15),   # A
    
    ('s', 0, 0.05),     # Pausa curta entre palavras

    # GAP (G-É-P)
    ('s', 0, 0.02),     # G
    ('v', 'eh', 0.18),  # É (Enfático)
    ('s', 0, 0.02),     # P (Seco)
    
    ('s', 0, 0.10),     # Pausa (Respiração)

    # TO - DOS
    ('s', 0, 0.02),     # T
    ('v', 'o', 0.10),   # O
    ('s', 0, 0.02),     # D
    ('v', 'o', 0.10),   # O
    ('n', 0, 0.08),     # S
    
    ('s', 0, 0.02),     # Pausa micro

    # OS
    ('v', 'o', 0.10),   # O
    ('n', 0, 0.08),     # S
    
    ('s', 0, 0.02),     # Pausa

    # BE - TI - NHAS
    ('s', 0, 0.02),     # B
    ('v', 'eh', 0.10),  # É
    ('s', 0, 0.02),     # T
    ('v', 'i', 0.10),   # I
    ('v', 'nh', 0.12),  # NH
    ('v', 'a', 0.15),   # A
    ('n', 0, 0.15),     # S final
]

# --- MONTAGEM DO ÁUDIO (COM CORREÇÃO DE ESTALOS) ---
audio_final = np.array([])
audio_final_list = [] # Usar lista é mais rápido que concatenar numpy toda hora

print("Renderizando a humilhação dos betinhas V2...")

for item in roteiro:
    if len(item) == 3:
        tipo, valor, duracao = item
    else:
        continue 

    segment = np.array([]) # Inicializa vazio para segurança

    if tipo == 'v': # Vogal
        if valor in VOGAIS:
            f1, f2 = VOGAIS[valor]
        else:
            f1, f2 = (500, 1500)

        wave = generate_sawtooth(PITCH, duracao)
        
        # --- AQUI ESTÁ O SEGREDO DA SUAVIDADE ---
        # Aumentei o fade para 400 amostras (~10ms)
        # Isso remove o som de "metralhadora"
        fade_len = min(400, len(wave) // 2) 
        
        envelope = np.ones(len(wave))
        if fade_len > 0:
            envelope[:fade_len] = np.linspace(0, 1, fade_len) # Entrada suave
            envelope[-fade_len:] = np.linspace(1, 0, fade_len) # Saída suave
        
        wave = wave * envelope
        segment = apply_formant_filter(wave, f1, f2)
        
    elif tipo == 's': # Stop / Silêncio
        # Silêncio não precisa de fade, mas precisa existir
        segment = generate_silence(duracao)
        
    elif tipo == 'n': # Noise / Chiado
        wave = generate_noise(duracao)
        
        fade_len = min(400, len(wave) // 2)
        envelope = np.ones(len(wave))
        if fade_len > 0:
            envelope[:fade_len] = np.linspace(0, 1, fade_len)
            envelope[-fade_len:] = np.linspace(1, 0, fade_len)
        
        wave = wave * envelope
        b, a = butter(2, 4000, btype='high', fs=SAMPLE_RATE)
        segment = lfilter(b, a, wave) * 0.3

    # Adiciona na lista
    if len(segment) > 0:
        audio_final_list.append(segment)

# Concatena tudo de uma vez no final (Melhor performance)
if audio_final_list:
    audio_final = np.concatenate(audio_final_list)
else:
    audio_final = np.zeros(100)

# Normalizar e Salvar
if np.max(np.abs(audio_final)) > 0:
    # Multiplico por 0.9 para garantir que não vai estourar (clipar)
    audio_final = 0.9 * audio_final / np.max(np.abs(audio_final))
    
write("toma_gap_v2.wav", SAMPLE_RATE, (audio_final * 32767).astype(np.int16))

print("Arquivo 'toma_gap_v2.wav' gerado! Agora deve fluir melhor.")