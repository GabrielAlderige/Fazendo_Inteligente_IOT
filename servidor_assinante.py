import paho.mqtt.client as mqtt
import json
import csv
import os        # ← essa linha está faltando
from datetime import datetime



ARQUIVO_CSV = 'dadosfazendagabriel.csv'
ALERTA_TEMP_MAX = 27.0
ALERTA_TEMP_MIN = 16.0
ALERTA_UMI_MAX = 88.0
ALERTA_UMI_MIN = 57.0

def inicializar_csv():
    cabecalho = ['timestamp', 'estufa', 'topico', 'temperatura', 'umidade', 'alertas']
    if not os.path.exists(ARQUIVO_CSV):
        with open (ARQUIVO_CSV, mode = 'w', newline = '', encoding = 'utf-8') as gabriel:
            writer = csv.writer(gabriel)
            writer.writerow(cabecalho)


def avaliar_alertas(temp: float, umi: float) -> list:
    alertas = []
    if temp > ALERTA_TEMP_MAX:
        alertas.append(f'Temperatura alta {temp}C')
    elif temp < ALERTA_TEMP_MIN:
        alertas.append(f'Temperatura baixa {temp}C')
    if umi > ALERTA_UMI_MAX:
        alertas.append(f'Umidade alta {umi}%')
    elif umi < ALERTA_UMI_MIN:
        alertas.append(f'Umidade baixa {umi}%')

    return alertas




def on_message(client, userdata, msg):
    try:
        dados = json.loads(msg.payload.decode('utf-8'))
    except (json.JSONDecodeError, UnicodeDecodeError):
        print(f'Mensagem invalida, ignorar topico: {msg.topic}')
        return

    
    estufa = dados.get('estufa', msg.topic)
    temp = dados.get('temperatura', 0.0)
    umi = dados.get('umidade', 0.0)

    alertas = avaliar_alertas(temp, umi)


    print(f'estufa: {estufa}')
    print(f'temperatura: {temp}C   |   umidade: {umi}%')
    if alertas:
        for g in alertas:
            print(f'alertas: {g}')

    salvar_csv(dados, alertas)




def on_connect(client, userdata, flags, rc, properties=None):
    if rc==0:
        client.subscribe('fazenda/#', qos=1)
        print("Conectado com sucessoo")



def salvar_csv(dados, alertas):
    with open(ARQUIVO_CSV, mode='a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            dados.get('timestamp'),
            dados.get('estufa'),
            dados.get('topico'),
            dados.get('temperatura'),
            dados.get('umidade'),
            '; '.join(alertas) if alertas else '—',
        ])
    

inicializar_csv()
cliente = mqtt.Client(
    mqtt.CallbackAPIVersion.VERSION2,
    client_id="fazenda_assinante",
    protocol=mqtt.MQTTv5,
)
cliente.on_connect = on_connect
cliente.on_message = on_message
cliente.connect('broker.hivemq.com', 1883, keepalive=60)
cliente.loop_forever()
    
    
    

