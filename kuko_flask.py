"""
Aplicações Distribuídas - Projeto 3
Grupo: 18
Números de aluno: 60275(Pedro Monteiro)
"""
from flask import Flask, request, jsonify
from kuko_data import Kuko
import ssl 
from kazoo.client import KazooClient
import signal
import sys
app = Flask(__name__)

@app.route('/login', methods = ["GET"])
def login():
    return 'Login'

# Route for registering a new question
@app.route('/question', methods=['POST'])
def rota_criar_pergunta():
    # Get JSON data from request
    dados = request.json
    return Kuko.rota_criar_pergunta(dados)

# Route for retrieving a question by its ID
@app.route('/question/<int:question_id>', methods=['GET'])
def get_question_by_id(question_id):
    
    return jsonify(Kuko.get_question_by_id(question_id))

# Rota para criar um novo conjunto de perguntas
@app.route('/qset', methods=['POST'])
def criar_qset():
    dados = request.json  
    return jsonify(Kuko.criar_qset(dados))

# Rota para criar um novo quiz
@app.route('/quiz', methods=['POST'])
def criar_quiz():
    dados = request.json

    return jsonify(Kuko.criar_quiz(dados))
    

# Rota para pesquisar o status de um quiz
@app.route('/quiz/<int:quiz_id>', methods=['GET'])
def pesquisar_quiz(quiz_id): 

    return jsonify(Kuko.pesquisar_quiz(quiz_id))
    
@app.route('/launch', methods=['POST'])
def launch_quiz():
    quiz_id = request.json.get('q')
   
    return jsonify(Kuko.launch_quiz(quiz_id))

# Rota para avançar para a próxima pergunta de um quiz
@app.route('/next', methods=['POST'])
def next_question():
    # Obtém o ID do quiz da solicitação POST
    quiz_id = request.json.get('id_quiz')
    # Atualiza o ZNode correspondente no ZooKeeper para indicar que o quiz avançou
    #zk = KazooClient(hosts='localhost:5000')  # Endereço do servidor ZooKeeper
    #zk.start()
    #zk.set(f'/quiz/{quiz_id}', b'next')  # Define o valor do ZNode para 'next'
    #zk.stop()
    
    return jsonify(Kuko.next_question(quiz_id))



@app.route('/reg', methods=['POST'])
def registrar_participante():
    dados = request.json 
   
    return jsonify(Kuko.registrar_participante(dados))
    


@app.route('/get', methods=['GET'])
def obter_pergunta_atual():
    # Extrair dados da requisição
    id_quiz = request.args.get('id_quiz')
    id_participante = request.args.get('Participant')
    
    return jsonify(Kuko.obter_pergunta_atual(id_quiz, id_participante))

@app.route('/rel', methods=['GET'])
def obter_resultados():
    # Obter os dados da solicitação
    quiz_id = request.args.get('quiz_id')
    participant_id = request.args.get('participant_id')
    print(quiz_id, participant_id)
    return jsonify(Kuko.obter_resultados(quiz_id, participant_id))

@app.route('/answer', methods=['POST'])
def responder_pergunta():
    data = request.json  
    return jsonify(Kuko.responder_pergunta(data))


if __name__ == '__main__':
    try:
        app.run(debug=True)
    except KeyboardInterrupt:
        print('You pressed Control-C! Exiting gracefully.')
        

