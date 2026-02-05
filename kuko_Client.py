"""
Aplicações Distribuídas - Projeto 3
Grupo: 18
Números de aluno: 60275(Pedro Monteiro)
"""
import requests
from kuko_stub import KukoStub


# URL base do servidor
base_url = 'http://localhost:5000'  # Substitua localhost:5000 pela URL real do seu servidor

def criar_pergunta(comando):
    # Dividir o comando para extrair a pergunta, respostas e resposta correta
    partes = comando.split(';')
    pergunta = partes[1]
    respostas = partes[2:-1]
    resposta_correta = int(partes[-1])

    # Enviar solicitação POST para criar uma nova pergunta
    url_create = f'{base_url}/question'
    data_create = {'question': pergunta, 'answers': respostas, 'k': resposta_correta}
    response = KukoStub.post(url_create, data_create)
    print("resposta do servidor: ", response)
    # Check if the request was successful (status code 200) and if the message key is not in the response
    if 'message' in response.json() and response.json()['message'] == 'Pergunta criada com sucesso':       
        question_id = response.json()['question_id']
        question_url = f'{base_url}/question/{question_id}'
        question_response = KukoStub.get(question_url)
        return question_response.json()
    else:
        # If there was an error in creating the question, print the error message
        print(response.json()['message'])
        return None  


# Função para criar um conjunto de perguntas
def criar_qset(comando):
    # Dividir o comando para extrair os IDs das perguntas
    ids_perguntas =  comando[1:]
    
    # Enviar solicitação POST para criar um novo conjunto de perguntas
    url = f'{base_url}/qset'
    data = {'Questions': ids_perguntas}
    response = KukoStub.post(url, data)
    
    # Retornar a resposta do servidor
    return response.json()


def criar_quiz(comando):
    qset_id = comando[1]
    pontuacoes = comando[2:]
    url = f'{base_url}/quiz'
    data = {'s': qset_id, 'p': pontuacoes}
    response = KukoStub.post(url, data)
    
    if response.status_code == 201:
        quiz_id = response.json().get('quiz_id')
        return(f"Quiz {quiz_id} criado com sucesso. {pesquisar_quiz(quiz_id)}")

    return response.json()

def pesquisar_quiz(quiz_id):
    url = f'{base_url}/quiz/{quiz_id}'
    response = KukoStub.get(url)
    
    if response.status_code == 200:
        quiz_info = response.json()
        return f"Status do Quiz {quiz_id}: {quiz_info.get('state')}"
    elif response.status_code == 404:
        return "Quiz não encontrado."
    else:
        return "Erro ao pesquisar o quiz."

def launch_quiz(comando):
    quiz_id = comando[1]
    url = f'{base_url}/launch'
    data = {'q': quiz_id}
    response = KukoStub.post(url, data)
    
    if response.status_code == 200:
        return(f"Quiz {quiz_id} lançado com sucesso.")
    elif response.status_code == 404:
        return("Quiz não encontrado.")
    else:
        return("Erro ao lançar o quiz.")

def next_question(comando):
    
    id_quiz = comando[1]
    url = f'{base_url}/next'
    data = {'id_quiz': id_quiz}
    
    #try:
    response = KukoStub.post(url, data)
    return response.json()
    #except requests.exceptions.RequestException as e:
        #return {'message': f'Erro na solicitação: {str(e)}'}

# Função para registrar um participante em um quiz
def register_participant(comando): 
    id_quiz = comando[1]
    id_participante = comando[2]
    url = f'{base_url}/reg'
    data = {'id_quiz': id_quiz, 'Participant': id_participante}
    response = KukoStub.post(url, data)
    return response.json()

# Função para obter a pergunta atual de um quiz
def get_question(comando):
    id_quiz = comando[1]
    id_participante = comando[2]
    # Enviar solicitação GET para obter a pergunta atual do quiz
    url = f'{base_url}/get?id_quiz={id_quiz}&Participant={id_participante}'
    response = KukoStub.get(url)
    
    # Verificar se a solicitação foi bem-sucedida
    if response.status_code == 200:
        # Obter a pergunta atual do corpo da resposta JSON
        print(response.json())
        pergunta_atual = response.json()[0].get('question')
        return(f'Pergunta atual do quiz (ID: {id_quiz}): {pergunta_atual}')
    else:
        # Exibir mensagem de erro
        return(f'Erro ao obter pergunta atual do quiz (ID: {id_quiz}): {response.json().get("message")}')


# Função para responder à pergunta atual de um quiz
def responder_pergunta(comando):

    quiz_id = int(comando[1])
    answer_choice = int(comando[2])
    participant_id = comando[3]  

    url = f'{base_url}/answer'
    data = {'Q': quiz_id, 'H': answer_choice, 'participant': participant_id}
    response = KukoStub.post(url, data)
    return response.json()

def obter_relatorio_resultados(comando):
    quiz_id = int(comando[1])
    participant_id = int(comando[2])

    url = f'{base_url}/rel?quiz_id={quiz_id}&participant_id={participant_id}'
    response = KukoStub.get(url)
    if response.status_code == 200:
        return response.json()
    else:
        return {'message': f"Erro ao obter relatório de resultados: {response.json().get('message')}"}

def executar_comandos():
    while True:
        comando = input("Digite o comando > ").strip().upper()
        comandoID = comando.split(';')[0]
        comando2 = []
        comando2 = comando.split(';')
        #print(comando2)
        if comandoID == 'QUESTION':  
            resultado = criar_pergunta(comando)
            print(resultado)

        elif comandoID == 'QSET':
            resultado = criar_qset(comando2)
            print(resultado)

        elif comandoID == 'QUIZ':
            resultado = criar_quiz(comando2)
            print(resultado)

        elif comandoID == 'LAUNCH':
            resultado = launch_quiz(comando2)
            print(resultado)
        elif comandoID == 'NEXT':
            resultado = next_question(comando2)
            print(resultado)

        elif comandoID == 'REG':
            resultado = register_participant(comando2)
            print(resultado)
        elif comandoID == 'GET':
            resultado = get_question(comando2)
            print(resultado)
        elif comandoID == 'ANS':
            resultado = responder_pergunta(comando2)
            print(resultado)
        elif comandoID == 'REL':
            resultado = obter_relatorio_resultados(comando2)
            print(resultado)
        else:
            print("Comando inválido. Tente novamente.")

if __name__ == '__main__':  
    try:
        executar_comandos()
    except KeyboardInterrupt:
        print('You pressed Control-C! Exiting gracefully.')
        


