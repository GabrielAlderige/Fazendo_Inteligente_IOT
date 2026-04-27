import json
import random
import time
from datetime import datetime
import paho.mqtt.client as mqtt



ESTUFAS = {
    'ESTUFA 1 (Tomates)': {
        'topico': 'fazenda/estufa1/sensor',
        'temp_min': 20,
        'temp_max': 40,
        'umid_min': 60,
        'umid_max': 80,
    },

    'ESTUFA 2 (Alfaces)': {
        'topico': 'fazenda/estufa2/sensor',
        'temp_min': 15,
        'temp_max': 22,
        'umid_min': 70,
        'umid_max': 90,
    },

    'ESTUFA 3 (Morango)': {
        'topico': 'fazenda/estufa3/sensor',
        'temp_min': 18,
        'temp_max': 25,
        'umid_min': 20,
        'umid_max': 50,
    },

    'ESTUFA 4 (Ervas Finas)': {
        'topico': 'fazenda/estufa4/sensor',
        'temp_min': 12,
        'temp_max': 26,
        'umid_min': 50,
        'umid_max': 80,
    },
}




def on_connect(client, userdata, flags, rc, properties=None):
    if rc == 0 :
        print("Publicador conectado ao broker")
    else:
        print(f"falha na conexao, codigo: {rc}")


def on_disconnect(client, userdata, rc, properties=None, reasoncode=None):
    print("Publicador desconectado do broker")






def publicar_dados(client):
    ciclo = 1
    while True:
        for nome, cfg in ESTUFAS.items ():
            temperatura = round(random.uniform(cfg["temp_min"], cfg["temp_max"]), 1)
            umidade = round(random.uniform(cfg["umid_min"], cfg["umid_max"]), 1)

            payload = json.dumps({
                'estufa': nome,
                'temperatura': temperatura,
                'umidade': umidade,
                'timestamp': datetime.now().strftime('%d-%m-%Y %H:%M:%S'),
            })

            client.publish(cfg['topico'], payload, qos=1)
        ciclo+=1
        time.sleep(3)




if __name__ == '__main__':
    cliente = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        client_id="fazendo_publicador",
        protocol=mqtt.MQTTv5,
    )

    cliente.on_connect = on_connect
    cliente.on_disconnect = on_disconnect

    cliente.connect('broker.hivemq.com', 1883, keepalive = 60)
    cliente.loop_start()
    time.sleep(2)
    publicar_dados(cliente)
