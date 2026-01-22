"""
=========================================================================
                                APP.PY
=========================================================================

Objetivo: Módulo principal da aplicação flask. Desta forma, nele inicializamos 
a aplicação e definimos as rotas HTTP da API

Responsabilidades:
- Inicializar a aplicação Flask
- Definir as rotas HTTP da aplicação
- Preparar e estruturar os dados enviados para os templates HTML

Observação:
A lógica de integração com a API externa está isolada no módulo
`services.external_api`, mantendo este arquivo focado em controle
de fluxo e renderização.

"""

#=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-*/
                                                                    # IMPORTAÇÕES 
#=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-*/

from dataclasses import fields
from flask import Flask, render_template, abort
from flask import Flask, render_template
from services.external_api import (
    fetch_all_pages,
    get_platforms,
    get_accounts,
    get_fields,
    get_insights
)

#=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-*/
                                                # INICIALIZAÇÃO E CONFIGURAÇÕES DE DADOS ESTATÍSTICOS
#=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-*/

# Inicialização da aplicação Flask
app = Flask(__name__)

# Dados que serão exibidos na rota inicial
MEU_PERFIL = {
    "nome": "Joao Pedro Mendes Fonseca",
    "email": "jmendesfonseca7@gmail.com",
    "linkedin": "https://shre.ink/5xIS"
}

#=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-*/
                                                            # REQUISIÇÕES GET PARA ENDPOINTS
#=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-*/

#=========================================================================
                        # ROTA INICIAL /
#=========================================================================
@app.route("/", methods=["GET"])
def dados_pessoais():
    """
    Objetivo: Exibe informações pessoais, servindo como uma apresentação

    Parâmetros de Saída: HTML renderizado com os dados do perfil.
    """
    return render_template("informacoes.html", perfil=MEU_PERFIL)

#=========================================================================
                        # ROTA /{{plataforma}}
#=========================================================================
@app.route("/<platform>")
def relatorio_plataformas(platform):

    """
    Objetivo: Exibe o relatório detalhado de anúncios para uma plataforma específica.

    Parâmetros de Entrada: - Buscar os insights disponíveis
                           - Organiza os dados em formato tabular

    Parâmetros de Saída: HTML renderizado com os dados da plataforma.
    """

    platforms = get_platforms()
    platform_info = next(
        (p for p in platforms if p["value"] == platform),
        None
    )

    if not platform_info:
        return "Plataforma inválida", 404

    accounts = get_accounts(platform)
    fields = get_fields(platform)

    rows = []

    for account in accounts:
        insights = get_insights(
            platform=platform,
            account_id=account["id"],
            token=account["token"],
            fields=[f["value"] for f in fields]
        )

        for insight in insights:
            rows.append({
                "account_name": account["name"],
                "insight": insight
            })

    return render_template(
        "anuncios.html",
        platform_name=platform_info["text"],
        fields=fields,
        rows=rows
    )


#=========================================================================
                        # ROTA /{{plataforma}}/resumo
#=========================================================================

@app.route("/<platform>/resumo")
def platform_summary(platform):
    """
    Objetivo: trazer uma tabela similar, mas colapsando em uma única linha todas 
    as linhas que forem da mesma conta, ficando apenas uma linha para cada conta

    Parâmetros de Entrada: - Identificador da Plataforma

    Parâmetros de Saída: HTML com resumo agregado da plataforma
    """
    # Valida a plataforma
    platforms = get_platforms()
    platform_info = next(
        (p for p in platforms if p["value"] == platform),
        None
    )

    if not platform_info:
        return "Plataforma inválida", 404

    accounts = get_accounts(platform)
    fields = get_fields(platform)
    field_values = [f["value"] for f in fields]

    rows = []

    for account in accounts:
        insights = get_insights(
            platform=platform,
            account_id=account["id"],
            token=account["token"],
            fields=field_values
        )

        aggregated = {}

        for insight in insights:
            for field in field_values:
                value = insight.get(field)

                if isinstance(value, (int, float)):
                    aggregated[field] = aggregated.get(field, 0) + value

        rows.append({
            "account_name": account["name"],
            "metrics": aggregated
        })

    return render_template(
        "resumo.html",
        platform_name=platform_info["text"],
        fields=fields,
        rows=rows
    )


#=========================================================================
                        # ROTA /{{geral}}
#=========================================================================
@app.route("/geral")
def relatorio_geral():
    """
    Objetivo: deve trazer todos os anúncios de todas as plataformas. Nesse 
    relatório devem ser adicionadas colunas para identificar por nome a plataforma 
    na qual o anúncio está sendo veiculado, além do nome conta que esta veiculando o 
    anúncio.

    Parâmetros de Entrada: - Identificador da Plataforma

    Parâmetros de Saída: HTML com resumo agregado da plataforma
    """
    platforms = get_platforms()

    platform_map = {p["value"]: p["text"] for p in platforms}

    all_fields_map = {}

    for platform in platform_map.keys():
        fields = get_fields(platform)
        for field in fields:
            all_fields_map[field["value"]] = field["text"]

    all_field_values = list(all_fields_map.keys())

    rows = []

    for platform_value, platform_name in platform_map.items():
        accounts = get_accounts(platform_value)
        fields = get_fields(platform_value)
        field_values = [f["value"] for f in fields]

        for account in accounts:
            insights = get_insights(
                platform=platform_value,
                account_id=account["id"],
                token=account["token"],
                fields=field_values
            )

            for insight in insights:
                row = {
                    "platform": platform_name,
                    "account_name": account["name"]
                }

                for field in all_field_values:
                    row[field] = insight.get(field, "")

                if "cpc" not in field_values:
                    clicks = insight.get("clicks")
                    spend = insight.get("spend")

                    if clicks and spend:
                        row["cpc"] = round(spend / clicks, 2)

                rows.append(row)

    return render_template(
        "geral.html",
        fields=all_fields_map,
        rows=rows
    )

#=========================================================================
                        # ROTA /geral/resumo
#=========================================================================
@app.route("/geral/resumo")
def relatorio_geral_resumo():
    """
    Objetivo: deve trazer uma tabela similar, mas colapsando em uma única linha 
    todas as linhas que forem da mesma plataforma

    Parâmetros de Entrada: - Identificador da Plataforma

    Parâmetros de Saída: HTML com resumo agregado da plataforma
    """

    platforms = get_platforms()

    platform_map = {p["value"]: p["text"] for p in platforms}
    all_fields_map = {}

    for platform in platform_map.keys():
        fields = get_fields(platform)
        for field in fields:
            all_fields_map[field["value"]] = field["text"]

    all_field_values = list(all_fields_map.keys())

    rows = []

    for platform_value, platform_name in platform_map.items():
        accounts = get_accounts(platform_value)
        fields = get_fields(platform_value)
        field_values = [f["value"] for f in fields]

        aggregated_metrics = {}

        for account in accounts:
            insights = get_insights(
                platform=platform_value,
                account_id=account["id"],
                token=account["token"],
                fields=field_values
            )

            for insight in insights:
                for field in all_field_values:
                    value = insight.get(field)

                    if isinstance(value, (int, float)):
                        aggregated_metrics[field] = aggregated_metrics.get(field, 0) + value

        rows.append({
            "platform": platform_name,
            "metrics": aggregated_metrics
        })

    return render_template(
        "geral_resumo.html",
        fields=all_fields_map,
        rows=rows
    )

#=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-*/
                                                            # EXECUÇÃO DA APLICAÇÃO
#=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-*/
if __name__ == "__main__":
    app.run(debug=True)
