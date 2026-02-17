import numpy as np
from scipy.io.wavfile import write
from scipy.signal import lfilter

# --- CONFIGURAÇÕES DO "CORPO VIRTUAL" ---
SAMPLE_RATE = 44100  # Qualidade de CD
DURATION = 1.0       # Segundos

def generate_glottal_source(freq, duration, sample_rate):
    """
    Simula as cordas vocais vibrando (o som 'bruto').
    Usa uma onda Dente de Serra (Sawtooth) que é rica em harmônicos.
    """
    t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
    # A mágica do som bruto:
    source = 0.5 * (1 - 2 * (freq * t % 1)) 
    return source

def apply_throat_filter(sound, f1, f2, bw, sample_rate):
    """
    Simula o formato da garganta/boca.
    F1 e F2 são as frequências de ressonância (Formantes).
    É isso que transforma o 'Zumbido' em 'Vogal'.
    """
    # Criamos coeficientes de filtro para simular a ressonância
    # (Matemática de DSP simplificada para ressonadores)
    
    def get_resonator_coeffs(f, bw):
        r = np.exp(-np.pi * bw / sample_rate)
        theta = 2 * np.pi * f / sample_rate
        a = [1, -2 * r * np.cos(theta), r * r]
        b = [1 - r] # Ganho para manter volume constante
        return b, a

    # Filtro 1 (Abertura da mandíbula)
    b1, a1 = get_resonator_coeffs(f1, bw)
    filtered_sound = lfilter(b1, a1, sound)
    
    # Filtro 2 (Posição da língua)
    b2, a2 = get_resonator_coeffs(f2, bw)
    filtered_sound = lfilter(b2, a2, filtered_sound)
    
    return filtered_sound

# --- A BRINCADEIRA COMEÇA AQUI ---

# 1. Definir o tom da voz (Frequência Fundamental)
PITCH = 400  # 120Hz (Voz masculina grave). Tente 220 ou 440 para agudo.

# 2. Gerar o som da garganta (Glote)
source_wave = generate_glottal_source(PITCH, DURATION, SAMPLE_RATE)

# 3. Escolher a "Geometria da Boca" (Formantes)
# Tente mudar estes valores para mudar a vogal!
# Vogal "A" (aproximado): F1=700, F2=1200
# Vogal "I" (aproximado): F1=300, F2=2500
# Vogal "U" (aproximado): F1=300, F2=800

print("Esculpindo a vogal 'A'...")
vogal_a = apply_throat_filter(source_wave, f1=700, f2=1200, bw=100, sample_rate=SAMPLE_RATE)

print("Esculpindo a vogal 'I'...")
vogal_i = apply_throat_filter(source_wave, f1=300, f2=250, bw=100, sample_rate=SAMPLE_RATE)

# Juntando as duas sons (A -> I)
final_sound = np.concatenate((vogal_a, vogal_i))

# Normalizar (para não estourar o ouvido)
final_sound = final_sound / np.max(np.abs(final_sound))

# Salvar arquivo
filename = "minha_primeira_voz.wav"
write(filename, SAMPLE_RATE, (final_sound * 32767).astype(np.int16))

print(f"Pronto! Arquivo '{filename}' gerado. Ouça o robô falando 'Aaaa-Iiii'.")