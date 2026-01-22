"""
=========================================================================
                Camada de Comunicação com API Stract
=========================================================================

Objetivo: Módulo responsável pela comunicação com a API Externa da Stract. 
Portanto, aqui centralizo todas as requisições realizadas via métodos HTTP, 
focando no método de autenticação, e estrutura das respostas.


Responsabilidades:
- Gerenciamento da autenticação com a API via token Bearer.
- Realização de requisições GET para a coleta de dados e endpoints da API.
- Normalização de dados para uso interno. 

Importações:
- requests: Para criação de lógica de integrações com a API externa.
"""

#=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-*/
                                                                    # IMPORTAÇÕES 
#=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-*/
import requests

#=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-*/
                                                            # CONFIGURAÇÕES DA API EXTERNA
#=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-*/
# URL da API externa - Stract
API_BASE = "https://sidebar.stract.to/api"

# Token para autenticação
TOKEN = "SelecaoStract2026"
# 
HEADERS = {
    "Authorization": f"Bearer {TOKEN}"
}

#=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-*/
                                                            # REQUISIÇÕES GET PARA CONSULTA DADOS
#=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-*/

#=========================================================================
               # Função de Consulta nas páginas
#=========================================================================
def fetch_all_pages(endpoint, params):
    """
    Objetivo: Realiza uma requisição paginada para a API e retorna todos os resultados.


    Parâmetros de Entrada:
        endpoint (str): Endpoint da API (ex: 'accounts', 'fields')
        params (dict): Parâmetros de query utilizados na requisição

    Parâmtros de Saída:
        list: Lista consolidada com todos os itens retornados pela API
    """
    page = 1
    total_pages = 1
    results = []

    while page <= total_pages:
        params["page"] = page

        response = requests.get(
            f"{API_BASE}/{endpoint}",
            params=params,
            headers=HEADERS
        )
        response.raise_for_status()

        data = response.json()
        key = next(k for k in data if isinstance(data[k], list))
        results.extend(data[key])

        total_pages = data.get("pagination", {}).get("total", 1)
        page += 1

    return results

#=========================================================================
               # Função de Consulta nas plataformas
#=========================================================================
def get_platforms():
    """"
    Objetivo: Esta função retorna a lista de plataformas disponíveis na API

    Parâmetros de Entrada: Nenhum

    Parâmetros de Saída: Lista de plataformas disponíveis na API
    """
    response = requests.get(
        f"{API_BASE}/platforms",
        headers=HEADERS
    )
    response.raise_for_status()

    data = response.json()

    if "platforms" not in data:
        raise ValueError(f"Resposta inesperada da API: {data}")

    return data["platforms"]

#=========================================================================
               # Função de Consulta nas contas das plataformas
#=========================================================================

def get_accounts(platform):
    """
    Objetivo: Retorna todas as contas (accounts) disponíveis para uma plataforma.

    Parâmetros de Entrada: platform (str) - Nome da Plataforma

    Parâmetros de Saída: Lista de contas disponíveis para a plataforma
    """
    return fetch_all_pages("accounts", {"platform": platform})

#=========================================================================
               # Função de Consulta nos campos
#=========================================================================
def get_fields(platform):
    """
    Objetivo: Retorna todos os campos (fields) disponíveis para uma plataforma.

    Parâmetros de Entrada: platform (str) - Nome da Plataforma

    Parâmetros de Saída: Lista de campos disponíveis para a plataforma

    """
    return fetch_all_pages("fields", {"platform": platform})


#=========================================================================
               # Função de Consulta nos insights das plataformas
#=========================================================================
def get_insights(platform, account_id, token, fields):
    """
    Objetivo: Retorna os insights de uma conta específica com base nos campos 
    solicitados.

    Parâmetros de Entrada: platform (str) - Nome da Plataforma
                          account_id (str) - ID da Conta
                          token (str) - Token de Acesso
                          fields (list) - Lista de Campos

    Parâmetros de Saída: Lista de insights retornados pela API
    """

    response = requests.get(
        f"{API_BASE}/insights",
        params={
            "platform": platform,
            "account": account_id,
            "token": token,
            "fields": ",".join(fields)
        },
        headers=HEADERS
    )
    response.raise_for_status()

    return response.json()["insights"]
