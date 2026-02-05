"""
Aplicações Distribuídas - Projeto 3
Grupo: 18
Números de aluno: 60275(Pedro Monteiro)
"""
from setup_db import conectar_bd
from datetime import datetime


class Kuko:

    def rota_criar_pergunta(dados):
        # Extract data from JSON
        question_texto = dados.get('question')
        respostas = dados.get('answers')
        resposta_correta = dados.get('k')
        print(question_texto, respostas, resposta_correta)
        # Validate received data
        if not question_texto or not respostas or not resposta_correta or len(respostas) < int(resposta_correta):
            return {'message': 'Dados incompletos ou inválidos'}, 400
        
        # Call the function to create the question in the database
        conn, cursor = conectar_bd()
        
        # Insert the question into the 'question' table
        cursor.execute("INSERT INTO question (Question, Answers, K) VALUES (?, ?, ?)", (question_texto, ';'.join(respostas), resposta_correta))
        conn.commit()
        
        # Get the ID of the newly created question
        question_id = cursor.lastrowid
        
        conn.close()
        
        # Return the success message along with the question ID
        return {'message': 'Pergunta criada com sucesso', 'question_id': question_id}, 201


    def get_question_by_id(question_id):
        conn, cursor = conectar_bd()
        
        # Retrieve the question from the database based on its ID
        cursor.execute("SELECT Question, Answers, K FROM question WHERE id_question = ?", (question_id,))
        question_data = cursor.fetchone()
        
        conn.close()
        
        # Check if the question exists
        if question_data:
            # Format the question data
            question_text, answers, correct_answer = question_data
            formatted_question = {
                'question': question_text,
                'answers': answers.split(';'),
                'correct_answer': correct_answer
            }
            
            # Return the formatted question
            return formatted_question, 200
        else:
            return {'message': 'Pergunta não encontrada'}, 404

    def criar_qset(dados):
        # Extrair dados da requisição JSON
        id_perguntas = dados.get('Questions')
        
        # Validar os dados recebidos
        if not id_perguntas:
            return {'message': 'Dados incompletos ou inválidos'}, 400
        
        try:
            # Chamar a função para criar o conjunto de perguntas no banco de dados
            conn, cursor = conectar_bd()
            
            # Verificar se os IDs das perguntas existem na tabela 'question'
            for id_pergunta in id_perguntas:
                cursor.execute("SELECT id_question FROM question WHERE id_question = ?", (id_pergunta,))
                if not cursor.fetchone():
                    conn.close()
                    return {'message': f'Pergunta com ID {id_pergunta} não encontrada'}, 404
           # Transforma a lista de IDs em uma string separada por vírgulas
            id_perguntas_str = ','.join(map(str, id_perguntas))

            # Inserir o conjunto de perguntas na tabela 'qset'
            cursor.execute("INSERT INTO qset (id_question) VALUES (?)", (id_perguntas_str,))
            conn.commit()

            
            # Obtém o ID do conjunto de perguntas recém-criado
            id_qset = cursor.lastrowid
            
            conn.close()
            
            return {'message': 'Conjunto de perguntas criado com sucesso', 'qset_id': id_qset}, 201
        
        except Exception as e:
            return {'message': f'Erro ao criar conjunto de perguntas: {str(e)}'}, 500


    def criar_quiz(dados):
 
        # Extract data from the JSON request
        qset_id = dados.get('s')
        pontuacoes = dados.get('p')
        
        # Validate the received data
        if not qset_id or not pontuacoes:
            return {'message': 'Dados incompletos ou inválidos'}, 400
        
        try:
            conn, cursor = conectar_bd()
            
            # Get the current timestamp for when the quiz is created
            timestamp_p = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Insert the quiz into the 'quiz' table along with timestamp_p
            cursor.execute("INSERT INTO quiz (id_set, State, Points, timestamp_p) VALUES (?, ?, ?, ?)",
                        (qset_id, 'PREPARED', ';'.join(map(str, pontuacoes)), timestamp_p))
            conn.commit()
            
            # Get the ID of the newly created quiz
            quiz_id = cursor.lastrowid
            
            conn.close()
            
            return {'message': 'Quiz criado com sucesso', 'quiz_id': quiz_id}, 201
        except Exception as e:
            return {'message': f'Erro ao criar o quiz: {str(e)}'}, 500
        


    def pesquisar_quiz(quiz_id):
        conn, cursor = conectar_bd()
        
        # Procurar o quiz na tabela 'quiz'
        cursor.execute("SELECT State FROM quiz WHERE id_quiz = ?", (quiz_id,))
        quiz = cursor.fetchone()
        
        conn.close()
        
        # Verificar se o quiz existe
        if quiz:
            return {'quiz_id': quiz_id, 'state': quiz[0]}, 200
        else:
            return {'message': 'Quiz não encontrado'}, 404
        

    def launch_quiz(quiz_id):
        try:
            print(f"Launching quiz with ID: {quiz_id}")

            conn, cursor = conectar_bd()

            if conn is None or cursor is None:
                raise Exception("Failed to establish database connection.")

            print(f"Connection: {conn}, Cursor: {cursor}")

            # Update the state of the quiz to "ONGOING" and set the first question number to 1
            cursor.execute("UPDATE quiz SET State = ?, question_i = ? WHERE id_quiz = ?", ("ONGOING", 1, quiz_id))
            print(f"Update executed: {cursor.rowcount} rows affected")
            conn.commit()
            conn.close()

            return {'message': f'Quiz {quiz_id} launched successfully.', 'quiz_id': quiz_id}, 200
        except Exception as e:
            import traceback
            print("Exception occurred:", traceback.format_exc())
            return {'message': f'Error launching the quiz: {str(e)}'}, 500



    def next_question(quiz_id):
        # Atualiza o número da próxima pergunta do quiz na base de dados
        points = []
        conn, cursor = conectar_bd()
        cursor.execute("SELECT question_i, Points FROM quiz WHERE id_quiz = ?", (quiz_id,))
        result = cursor.fetchone()
        if result:
            current_question_i, points = result
            next_question_i = current_question_i + 1
            print("points: " , len(points))
            points = points.split(';')
            
            # Verifica se a próxima pergunta excede o número de pontos do quiz
            if next_question_i > len(points):
                # Se sim, atualiza o estado do quiz para 'ENDED' e a timestamp
                cursor.execute("UPDATE quiz SET State = ?, timestamp_e = ? WHERE id_quiz = ?", ('ENDED', datetime.now(), quiz_id))
                conn.commit()
                conn.close()
                return {'message': f'Quiz {quiz_id} finalizado.'}, 200

            # Se não, atualiza o número da próxima pergunta
            cursor.execute("UPDATE quiz SET question_i = ? WHERE id_quiz = ?", (next_question_i, quiz_id))
            conn.commit()
            conn.close()

            # Retorna uma mensagem de sucesso com o ID da próxima pergunta
            return {'message': f'Avançou para a próxima pergunta do quiz {quiz_id}.', 'next_question_id': next_question_i}, 200
        else:
            conn.close()
            # Retorna 404 se o quiz não for encontrado
            return {'message': f'Quiz {quiz_id} não encontrado.'}, 404


    def registrar_participante(dados):
        # Extrair dados da requisição JSON
        id_quiz = dados.get('id_quiz')
        id_participante = dados.get('Participant')
        
        # Validar os dados recebidos
        if not id_quiz or not id_participante:
            return {'message': 'Dados incompletos ou inválidos'}, 400
        
        try:
            conn, cursor = conectar_bd()
            
            # Verificar se o quiz existe
            cursor.execute("SELECT id_quiz FROM quiz WHERE id_quiz = ?", (id_quiz,))
            if not cursor.fetchone():
                conn.close()
                return {'message': 'Quiz não encontrado'}, 404
            
            # Verificar se o participante já está registrado no quiz
            cursor.execute("SELECT Participants FROM quiz WHERE id_quiz = ?", (id_quiz,))
            participants_row = cursor.fetchone()
            if participants_row:
                current_participants = participants_row[0]
                if current_participants is None:
                    current_participants = ""
                # Verificar se o participante já está na lista de participantes
                if id_participante in current_participants.split(';'):
                    conn.close()
                    return {'message': 'Participante já registrado neste quiz'}, 400
            
            # Concatenar o ID do participante com os participantes existentes
            if current_participants:
                updated_participants = current_participants + ';' + id_participante
            else:
                updated_participants = id_participante

            # Atualizar o campo Participants na tabela quiz apenas para o ID do quiz fornecido
            cursor.execute("UPDATE quiz SET Participants = ? WHERE id_quiz = ? ", (updated_participants, id_quiz))
            conn.commit()
            
            conn.close()
            return {'message': f'Participante {id_participante} registrado com sucesso'}, 201

        
        except Exception as e:
            return {'message': f'Erro ao registrar participante: {str(e)}'}, 500



    def obter_pergunta_atual(id_quiz, id_participante):
        
        # Validar os dados recebidos
        if not id_quiz or not id_participante:
            return {'message': 'Dados incompletos ou inválidos'}, 400
        
        try:
            conn, cursor = conectar_bd()
            
            # Verificar se o quiz existe e está no estado ONGOING
            cursor.execute("SELECT State , question_i FROM quiz WHERE id_quiz = ?", (id_quiz,))
            quiz_info = cursor.fetchone()
            if not quiz_info or quiz_info[0] != 'ONGOING':
                conn.close()
                return {'message': 'Quiz não encontrado ou não está em andamento'}, 404
            
            # Verificar se o participante está registrado no quiz
            cursor.execute("SELECT Participants FROM quiz WHERE id_quiz = ?", (id_quiz,))
            participants = cursor.fetchone()[0]
            if id_participante not in participants.split(';'):
                conn.close()
                return {'message': 'Participante não registrado no quiz'}, 403
            
            # Obter a pergunta atual do quiz
            cursor.execute("SELECT Question FROM question WHERE id_question = ?", (quiz_info[1],))
            question = cursor.fetchone()[0]
            
            conn.close()
            return {'message': 'Pergunta atual obtida com sucesso', 'question': question}, 200
        
        except Exception as e:
            return {'message': f'Erro ao obter pergunta atual: {str(e)}'}, 500


 
    def responder_pergunta(data):
        quiz_id = data.get('Q')
        answer_choice = data.get('H')
        participant_id = data.get('participant')
        
        if not quiz_id or not answer_choice or not participant_id:
            return {'message': 'Dados incompletos ou inválidos'}, 400

        conn, cursor = conectar_bd()
        
        try:
            # Verify if the quiz is ongoing
            cursor.execute("SELECT State, question_i, id_set FROM quiz WHERE id_quiz = ?", (quiz_id,))
            quiz = cursor.fetchone()
            if not quiz or quiz[0] != 'ONGOING':
                return {'message': 'Quiz não está em andamento ou não existe'}, 400
            
            question_index = quiz[1]
            id_set = quiz[2]
            
            # Verify if the participant is registered
            cursor.execute("SELECT Participants FROM quiz WHERE id_quiz = ?", (quiz_id,))
            participants = cursor.fetchone()
            if not participants:
                return {'message': 'Participante não registrado no quiz'}, 400

            participants_list = participants[0].split(';')
            if participant_id not in participants_list:
                return {'message': 'Participante não registrado no quiz'}, 400
            
            # # Get the current question ID from the quiz table
            cursor.execute("SELECT question_i FROM quiz WHERE id_quiz = ?", (quiz_id,))
            current_question_id = cursor.fetchone()
            print("current question_id: ", current_question_id)

            if not current_question_id:
                return {'message': 'Pergunta atual não encontrada'}, 400
            
            print(f"current_question_id: {current_question_id}")
            
            # Assuming we're dealing with only the first question ID for now
            current_question_id = current_question_id[0]
            
            # Verify the answer choice and save it
            cursor.execute("SELECT K FROM question WHERE id_question = ?", (current_question_id,))
            answers = cursor.fetchone()
            if not answers:
                return {'message': 'Respostas não encontradas para a pergunta atual'}, 400
            print("answers : ", answers)
            answers_list = int(answers[0])
            print("answers list : ", answers_list)
            
            if answers_list:
                cursor.execute("INSERT INTO results (id_quiz, question_i, Participants, Answer) VALUES (?, ?, ?, ?)",
                            (quiz_id, question_index, participant_id, answer_choice))
                conn.commit()
                return {'message': 'Resposta registrada com sucesso'}, 200
            else:
                return {'message': 'Escolha de resposta inválida'}, 400

        except Exception as e:
            print(f"An error occurred: {str(e)}")
            return {'message': 'Erro ao processar a resposta'}, 500
        finally:
            conn.close()


    def obter_resultados(quiz_id, participant_id):
        try:
            if not quiz_id or not participant_id:
                return {'message': 'Dados incompletos ou inválidos'}, 400

            conn, cursor = conectar_bd()

            # Verificar se o participante está registrado no quiz
            cursor.execute("SELECT Participants FROM quiz WHERE id_quiz = ?", (quiz_id,))
            participants = cursor.fetchone()
            print("Participants:", participants)
            if not participants:
                conn.close()
                return {'message': 'Participante não registrado no quiz'}, 400

            participants_list = participants[0].split(';')
            if participant_id not in participants_list:
                conn.close()
                return {'message': 'Participante não registrado no quiz'}, 400


            # Obter as respostas corretas das perguntas
            # Obter as perguntas associadas ao quiz
            cursor.execute("SELECT id_set FROM quiz WHERE id_quiz = ?", (quiz_id,))
            id_set = cursor.fetchone()[0]
            cursor.execute("SELECT id_question FROM qset WHERE id_set = ?", (id_set,))
            questions_data = cursor.fetchone()
            questions = questions_data[0].split(',') if questions_data else []
            correct_answers = []
            for question in questions:
                cursor.execute("SELECT K FROM question WHERE id_question = ?", question)
                correct_answer = cursor.fetchone()
                if correct_answer:
                    correct_answers.append(correct_answer[0])
            print("Correct Answers:", correct_answers)
            print("Questions:", questions)

           # Obter as respostas do participante para o quiz
            cursor.execute("SELECT Answer FROM results WHERE id_quiz = ? AND Participants = ?", (quiz_id, participant_id))
            participant_answers = cursor.fetchall()
            participant_answers2 = []
            for answer_tuple in participant_answers:
                # Extract the answer string from the tuple and convert it to an integer
                answer = answer_tuple[0]
                answer_int = int(answer)
                participant_answers2.append(answer_int)

            print("Participant Answers:", participant_answers2)

            # Contar o número de respostas corretas do participante
            num_correct_answers = sum(1 for answer, correct_answer in zip(participant_answers2, correct_answers) if answer == correct_answer)

            print("Num Correct Answers:", num_correct_answers)

            # Obter o número total de perguntas e pontos do quiz
            cursor.execute("SELECT question_i , SUM(Points) FROM quiz WHERE id_quiz = ?", (quiz_id,))
            total_questions, total_points = cursor.fetchone()
            print("Total Questions:", total_questions)
            print("Total Points:", total_points)

            conn.close()

            return {'num_correct_answers': num_correct_answers, 'total_questions': total_questions, 'total_points': total_points}, 200

        except Exception as e:
            return {'message': f'Erro ao obter resultados: {str(e)}'}, 500







