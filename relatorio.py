"""Relatório de texto: os dados exibidos e baixados têm a mesma origem."""
import pandas as pd

def numero(x):
    return f"{x:,.0f}".replace(",", ".")

def percentual(x):
    return f"{x:.2f}".replace(".", ",") + "%"

def reais(x):
    return "R$ " + f"{x:,.2f}".translate(str.maketrans(",.", ".,"))

def gerar_relatorio(base, ano):
    r = base["anuais"].loc[base["anuais"]["ano"] == ano].iloc[0]
    motivos = base["motivos_ano"].loc[base["motivos_ano"]["ano"] == ano].sort_values("saidas_clientes",ascending=False)
    familias = base["financeiro_ano"].loc[base["financeiro_ano"]["ano"] == ano].sort_values("valor_liquido",ascending=False)
    motivo = motivos.iloc[0]
    familia = familias.iloc[0]
    yoy = "Não disponível (primeiro ano da série)" if pd.isna(r.crescimento_yoy_pct) else percentual(r.crescimento_yoy_pct)
    linhas = [
        "NEXUS TELECOM — RELATÓRIO ANALÍTICO",
        f"Ano de referência: {ano} | Série histórica: 2022 a 2026",
        "Empresa e dados fictícios para fins acadêmicos.",
        "",
        "1. CARTEIRA DE CLIENTES",
        f"Carteira inicial: {numero(r.base_inicial)}",
        f"Novas adesões: {numero(r.novos_clientes)}",
        f"Saídas integrais: {numero(r.saidas_integrais)}",
        f"Carteira final: {numero(r.base_final)}",
        f"Saídas da carteira inicial: {numero(r.saidas_da_base_inicial)}",
        f"Churn de clientes (coorte inicial): {percentual(r.churn_clientes_pct)}",
        "",
        "2. SERVIÇOS E RECEITA",
        f"Contratos recorrentes iniciais: {numero(r.contratos_recorrentes_iniciais)}",
        f"Cancelamentos de serviços: {numero(r.cancelamentos_servicos)}",
        f"Cancelamentos parciais: {numero(r.cancelamentos_parciais)}",
        f"Churn de serviços (coorte inicial): {percentual(r.churn_produtos_pct)}",
        f"MRR inicial: {reais(r.mrr_inicial)}",
        f"MRR perdida total: {reais(r.mrr_perdida_total)}",
        f"Churn de receita (coorte inicial): {percentual(r.churn_receita_pct)}",
        f"Faturamento líquido: {reais(r.faturamento_liquido)}",
        f"Faturamento recorrente: {reais(r.faturamento_recorrente)}",
        f"Faturamento pontual: {reais(r.faturamento_pontual)}",
        f"Valor recebido: {reais(r.valor_recebido)}",
        f"Crescimento anual do faturamento: {yoy}",
        "",
        "3. DESTAQUES",
        f"Categoria de saída mais frequente: {motivo.categoria_motivo} ({numero(motivo.saidas_clientes)} clientes).",
        f"Família com maior faturamento líquido: {familia.familia} ({reais(familia.valor_liquido)}).",
        "",
        "4. RECOMENDAÇÕES PARA DISCUSSÃO",
        f"Investigar os fatores associados à categoria {motivo.categoria_motivo}.",
        f"Monitorar retenção e qualidade da receita em {familia.familia}.",
        "Comparar churn, aquisição, receita recorrente e faturamento pontual.",
        "As associações observadas não demonstram causalidade.",
        "",
        "Fonte: resultados homologados da Fase 02 (base sintética).",
        "As taxas de churn usam a carteira/receita da coorte inicial.",
        "Saídas integrais e perdas totais incluem adesões do próprio ano.",
    ]
    return "\n".join(linhas)
