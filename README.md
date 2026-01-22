# API - Para Tratamento de Dados e Criação de Relátorios Stract

## 🌐 1. Visão Geral

Este projeto implementa uma aplicação em Flask responsável por consumir uma API externa de dados de anúncios da empresa Stract, realiza tratativas, normalização e agregação nos dados em diferentes níveis. Com isso, ela consegue exibir relatórios dinãmicos no navegador.

Certamente, o foco principal da solução é organização arquitetural, clareza de regras de negocio e tratamento de dados em multi-plataformas.

---

## 🎯 2. Objetivo do Projeto
Construir uma aplicação capaz de:

* Consumir dados de múltiplas plataformas de anúncios
* Gerar relatórios consolidados e dinâmicos
* Aplicar regras de negócio especifica
* Exibir resultados de forma limpa e organizada no navegador como uma tabela em formato csv

---

## ✍🏾 3. System Design

### Arquitetura da Solução
A aplicação segue uma arquitetura em camadas, separando responsabilidades, auxiliando em facil manutenção no futuro e mininmo de acolamento 
possivel entre regra de negocio e integração externa.

![Print da tela](diagrama.png)


### Estrutura do Projeto

```
├── app.py                      # Rotas HTTP e orquestração
├── services/
│   └── external_api.py         # Integração com a API da Stract
├── templates/
│   ├── anuncios.html            # Relatório por plataforma
│   ├── resumo.html             # Resumo por conta
│   ├── general.html            # Relatório geral
│   └── geral_resumo.html    # Resumo geral por plataforma
├── requirements.txt
└── README.md

```
---

## 🧰 4. Endpoints Principais

| Método | Rota           | Descrição                    |
|--------|----------------|------------------------------|
| GET    | /               | Rota inicial com dados do desenvolvedor      |
| GET   | /{{plataforma}}     | Relatório detalhado       |
| GET    | /{{plataforma}}/resumo         | Resumo por conta:       |
| GET   |/geral       | Visão global:        |
| GET    | /geral/resumo    | Resumo executivo: |

---

## 👨🏾‍💻 5. Como Executar

```
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Exemplo de acesso:

```
http://127.0.0.1:5000/meta_ads
http://127.0.0.1:5000/meta_ads/resumo
http://127.0.0.1:5000/geral
http://127.0.0.1:5000/geral/resumo
```

---

## ✅ 6. Conclusão

Este projeto fortalece aspectos importantes no desenvolvimento/consumo de APis:
* Consumo correto de APIs externas
* Modelagem e tratamento de dados
* Clareza e objeetividade na entrega




