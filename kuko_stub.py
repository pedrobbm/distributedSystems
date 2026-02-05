"""
Aplicações Distribuídas - Projeto 3
Grupo: 18
Números de aluno: 60275(Pedro Monteiro)
"""
import requests
import json

class KukoStub:

    # URL base do servidor
    base_url = 'http://localhost:5000'  
    def post(url_create, data_create):
       return requests.post(url_create, json=data_create)
    
    def get(url):
        return requests.get(url)
    
    def get_params(url, data):
        return requests.get(url, json=data)

