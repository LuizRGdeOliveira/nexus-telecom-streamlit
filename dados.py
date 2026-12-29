"""Leitura das bases homologadas; conserva a granularidade da Fase 04."""
from pathlib import Path
import pandas as pd

PASTA_DADOS = Path(__file__).resolve().parent / "dados"

def carregar_dados():
    pasta_resultados = str(PASTA_DADOS / "resultados_fase02")
    pasta_tratada = str(PASTA_DADOS / "tratada_fase02")
    anuais = pd.read_csv(pasta_resultados + "/indicadores_anuais.csv").sort_values("ano")
    mensais = pd.read_csv(pasta_resultados + "/indicadores_mensais.csv").sort_values("mes")
    serie = pd.read_csv(pasta_resultados + "/faturamento_serie_temporal.csv")
    motivos = pd.read_csv(pasta_resultados + "/categorias_clientes.csv").sort_values("saidas_clientes")
    motivos_ano = pd.read_csv(pasta_resultados + "/categorias_clientes_ano.csv").sort_values("ano")
    tipos = pd.read_csv(pasta_resultados + "/por_tipo_cliente_2026.csv").sort_values("tipo_cliente")
    regioes = pd.read_csv(pasta_resultados + "/por_regiao_2026.csv")
    familias = pd.read_csv(pasta_resultados + "/churn_familia_2026.csv").sort_values("churn_produtos_pct")
    financeiro = pd.read_csv(pasta_resultados + "/financeiro_familia_2026.csv").sort_values("valor_liquido")
    financeiro_ano = pd.read_csv(pasta_resultados + "/financeiro_familia_ano.csv").sort_values("ano")

    serie["competencia"] = pd.to_datetime(serie["competencia"])
    mensais["competencia"] = pd.to_datetime(mensais["mes"] + "-01")
    mensais["mes_num"] = mensais["competencia"].dt.month
    mensais["ano"] = mensais["competencia"].dt.year
    # A conversão para milhões ou milhares é apenas visual.
    anuais["receita_mi"] = anuais["faturamento_liquido"] / 1_000_000
    mensais["receita_mi"] = mensais["faturamento_liquido"] / 1_000_000
    serie["receita_mi"] = serie["valor_liquido"] / 1_000_000
    serie["movel_mi"] = serie["media_movel_3m"] / 1_000_000
    tipos["mrr_mil"] = tipos["mrr_perdida_total"] / 1000
    regioes["mrr_mil"] = regioes["mrr_perdida_total"] / 1000
    financeiro["receita_mi"] = financeiro["valor_liquido"] / 1_000_000
    financeiro_ano["receita_mi"] = financeiro_ano["valor_liquido"] / 1_000_000


    clientes = pd.read_csv(pasta_tratada + "/clientes.csv")
    contratos = pd.read_csv(pasta_tratada + "/contratos.csv")
    produtos = pd.read_csv(pasta_tratada + "/produtos.csv")

    ancoras = contratos[contratos["contrato_ancora"] == "Sim"]
    ancoras = ancoras[["id_cliente", "id_produto", "data_fim", "valor_contratado"]]
    ancoras = ancoras.rename(columns={"valor_contratado":"mensalidade_ancora"})
    observacoes = clientes.merge(ancoras, on="id_cliente", how="left")
    observacoes = observacoes.merge(produtos[["id_produto","familia"]], on="id_produto", how="left")
    observacoes["data_adesao"] = pd.to_datetime(observacoes["data_adesao"])
    observacoes["data_fim"] = pd.to_datetime(observacoes["data_fim"])
    fim_observado = observacoes["data_fim"].fillna(pd.Timestamp("2027-01-01"))
    observacoes["permanencia_meses"] = (fim_observado.dt.year-observacoes["data_adesao"].dt.year)*12 + (
        fim_observado.dt.month-observacoes["data_adesao"].dt.month)

    pf = observacoes[observacoes["tipo_cliente"] == "PF"]
    carteira_final = clientes.groupby("status_final").size().reset_index(name="clientes")
    # A observação é o status cadastral, não a taxa anual de churn.
    tabelas = {f.stem: pd.read_csv(f) for f in sorted((PASTA_DADOS / "resultados_fase02").glob("*.csv"))}
    return {
        "anuais": anuais,
        "mensais": mensais,
        "serie": serie,
        "motivos": motivos,
        "motivos_ano": motivos_ano,
        "tipos": tipos,
        "regioes": regioes,
        "familias": familias,
        "financeiro": financeiro,
        "financeiro_ano": financeiro_ano,
        "observacoes": observacoes,
        "pf": pf,
        "carteira_final": carteira_final,
        "tabelas": tabelas,
    }
