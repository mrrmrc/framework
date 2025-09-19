# FILE 1: main.py
from flask import Flask, request, jsonify
import json
import random
import numpy as np
import mido
import base64
import io
import os

app = Flask(__name__)

class SimpleMusicGenerator:
    """Generatore musicale semplificato per Railway deployment"""

    def __init__(self):
        self.cultural_scales = {
            'maqam_hijaz': [0, 100, 300, 500, 600, 800, 1000, 1200],
            'raga_yaman': [0, 200, 400, 600, 700, 900, 1100, 1200],
            'pentatonic_chinese': [0, 200, 400, 700, 900, 1200],
            'mode_dorian': [0, 200, 300, 500, 700, 900, 1000, 1200],
            'blues_scale': [0, 300, 500, 600, 700, 1000, 1200]
        }
        print(f"Generatore musicale inizializzato con {len(self.cultural_scales)} tradizioni")

    def generate_music(self, params):
        """Genera musica deterministicamente"""
        tradition_id = params.get('tradition_id', 'pentatonic_chinese')
        deterministic_seed = params.get('deterministic_seed', 12345)

        print(f"Generando musica: {tradition_id}, seed: {deterministic_seed}")

        # Set deterministico
        random.seed(deterministic_seed)
        np.random.seed(deterministic_seed)

        # Seleziona scala culturale
        scale_cents = self.cultural_scales.get(tradition_id, self.cultural_scales['pentatonic_chinese'])

        # Converte cents in MIDI notes
        midi_notes = [60 + int(cents/100) for cents in scale_cents[:7]]

        # Genera sequenza culturalmente coerente
        melody = self.generate_culturally_aware_melody(midi_notes, tradition_id, deterministic_seed)

        # Crea MIDI
        midi_data = self.create_midi(melody, tradition_id)

        return {
            'success': True,
            'tradition_used': tradition_id,
            'melody_notes': melody,
            'scale_used': scale_cents,
            'midi_base64': base64.b64encode(midi_data).decode('utf-8'),
            'generation_seed': deterministic_seed,
            'cultural_info': self.get_cultural_info(tradition_id),
            'algorithm_version': '4.1.0'
        }

    def generate_culturally_aware_melody(self, notes, tradition, seed):
        """Genera melodia con caratteristiche culturali specifiche"""
        random.seed(seed)
        melody = []

        # Parametri culturali specifici
        if 'maqam' in tradition:
            length = 20
            tonic_returns = [0, 4, 8, 12, 16, 19]
        elif 'raga' in tradition:
            length = 24
            tonic_returns = [0, 6, 12, 18, 23]
        elif 'pentatonic' in tradition:
            length = 16
            tonic_returns = [0, 8, 15]
        else:
            length = 18
            tonic_returns = [0, 9, 17]

        for i in range(length):
            if i in tonic_returns:
                melody.append(notes[0])
            else:
                if i > 0:
                    prev_note_idx = notes.index(melody[-1]) if melody[-1] in notes else 0

                    if 'maqam' in tradition:
                        movement = random.choice([-1, 0, 1, 1])
                    elif 'blues' in tradition:
                        movement = random.choice([-2, -1, 0, 1, 2])
                    else:
                        movement = random.choice([-2, -1, 0, 1, 2])

                    new_idx = max(0, min(len(notes)-1, prev_note_idx + movement))
                    melody.append(notes[new_idx])
                else:
                    melody.append(random.choice([notes[0], notes[4] if len(notes) > 4 else notes[0]]))

        return melody

    def create_midi(self, melody, tradition):
        """Crea file MIDI dalla melodia con timing culturale"""
        mid = mido.MidiFile()
        track = mido.MidiTrack()
        mid.tracks.append(track)

        # Tempo culturalmente appropriato
        if 'maqam' in tradition:
            tempo = 600000
        elif 'raga' in tradition:
            tempo = 550000
        elif 'blues' in tradition:
            tempo = 450000
        else:
            tempo = 500000

        track.append(mido.MetaMessage('set_tempo', tempo=tempo))

        time = 0
        for i, note_num in enumerate(melody):
            duration = 720 if i % 4 == 0 else 480

            track.append(mido.Message('note_on', channel=0,
                                    note=int(note_num), velocity=80, time=time))
            track.append(mido.Message('note_off', channel=0,
                                    note=int(note_num), velocity=0, time=duration))
            time = 0

        # Salva in memoria
        buffer = io.BytesIO()
        mid.save(file=buffer)
        return buffer.getvalue()

    def get_cultural_info(self, tradition_id):
        """Restituisce informazioni culturali sulla tradizione"""
        info_map = {
            'maqam_hijaz': {
                'origin': 'Medio Oriente',
                'characteristics': 'Intervalli microtonali, espressività emotiva',
                'typical_instruments': ['oud', 'qanun', 'ney']
            },
            'raga_yaman': {
                'origin': 'India del Nord',
                'characteristics': 'Movimenti graduali, ornamentazione ricca',
                'typical_instruments': ['sitar', 'tabla', 'tanpura']
            },
            'pentatonic_chinese': {
                'origin': 'Cina',
                'characteristics': 'Scala a 5 note, simmetrie naturali',
                'typical_instruments': ['erhu', 'guzheng', 'dizi']
            },
            'mode_dorian': {
                'origin': 'Europa medievale',
                'characteristics': 'Modo ecclesiastico, carattere contemplativo',
                'typical_instruments': ['organo', 'coro', 'flauto']
            },
            'blues_scale': {
                'origin': 'Stati Uniti',
                'characteristics': 'Blue notes, espressività emotiva',
                'typical_instruments': ['chitarra', 'armonica', 'pianoforte']
            }
        }

        return info_map.get(tradition_id, {
            'origin': 'Tradizione generica',
            'characteristics': 'Caratteristiche musicali standard',
            'typical_instruments': ['strumento generico']
        })

# Istanza globale
generator = SimpleMusicGenerator()

@app.route('/generate_music', methods=['POST'])
def generate_music():
    try:
        params = request.get_json()
        if not params:
            params = {
                'tradition_id': 'pentatonic_chinese',
                'deterministic_seed': 12345
            }

        print("Ricevuta richiesta generazione:", params)
        result = generator.generate_music(params)
        print("Generazione completata con successo")
        return jsonify(result)

    except Exception as e:
        print("Errore generazione:", str(e))
        return jsonify({
            'success': False,
            'error': str(e),
            'available_traditions': list(generator.cultural_scales.keys())
        }), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'healthy',
        'version': '4.1.0-railway',
        'service': 'cultural_music_generator',
        'available_traditions': list(generator.cultural_scales.keys()),
        'total_traditions': len(generator.cultural_scales)
    })

@app.route('/traditions', methods=['GET'])
def get_traditions():
    """Endpoint per vedere tutte le tradizioni disponibili"""
    traditions_info = {}
    for tradition in generator.cultural_scales.keys():
        traditions_info[tradition] = generator.get_cultural_info(tradition)

    return jsonify({
        'available_traditions': traditions_info,
        'total_count': len(traditions_info)
    })

@app.route('/')
def home():
    return jsonify({
        'message': 'Cultural Music Generator API v4.1',
        'status': 'active',
        'endpoints': {
            'health': '/health',
            'traditions': '/traditions',
            'generate': '/generate_music (POST)'
        }
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8000))
    app.run(host='0.0.0.0', port=port, debug=False)

# ===== FILE 2: requirements.txt =====
# Flask==2.3.3
# mido==1.3.0
# numpy

# ===== FILE 3: Procfile =====
# web: python main.py