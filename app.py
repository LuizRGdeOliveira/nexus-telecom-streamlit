"""Nexus Telecom — Fase 05: integração das análises em Streamlit.

Execute: python -m streamlit run app.py
"""
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import streamlit.components.v1 as components

from dados import carregar_dados, PASTA_DADOS
from graficos import construir_grafico, GRAFICOS, AZUL, VERDE, LARANJA
from relatorio import gerar_relatorio, numero, percentual, reais

st.set_page_config(page_title="Nexus Telecom | BI", page_icon="📊", layout="wide")

@st.cache_data
def dados_em_cache():
    """Evita reler as bases a cada interação na interface."""
    return carregar_dados()

def saudacao():
    nome = st.session_state.get("nome_usuario", "").strip() or "visitante"
    st.write(f"Olá, {nome}!")

def ano_selecionado():
    return st.session_state["ano_ref"]

def indicador(base, ano):
    return base["anuais"].loc[base["anuais"]["ano"] == ano].iloc[0]

def chart(fig, chave):
    fig.update_layout(template="plotly_white", separators=",.", font=dict(color="#22354A"))
    st.plotly_chart(fig, width="stretch", theme=None, key=chave,
                    config={"displaylogo": False, "responsive": True})

def inicio(base):
    st.title("Nexus Telecom")
    st.subheader("Inteligência de negócios em telecomunicações")
    st.write("Estudo de caso acadêmico: evolução da carteira, receita e cancelamentos entre 2022 e 2026.")
    a, b, c = st.columns(3)
    a.metric("Clientes cadastrados no período", numero(base["observacoes"]["id_cliente"].nunique()))
    b.metric("Meses analisados", numero(len(base["mensais"])))
    c.metric("Famílias de serviços", numero(base["financeiro"]["familia"].nunique()))
    st.markdown("#### Explore a aplicação")
    st.markdown(
        "- **Visão executiva:** desempenho anual e evolução mensal.\n"
        "- **Clientes e churn:** motivos de saída, segmentos e impacto financeiro.\n"
        "- **Produtos e serviços:** composição do faturamento e cancelamentos.\n"
        "- **Tabelas:** consultas estáticas dos resultados homologados.\n"
        "- **Gráficos:** visualizações Matplotlib, Seaborn e Plotly.\n"
        "- **Relatório:** síntese analítica em texto, com opção de download."
    )
    st.info("Informe seu nome e selecione uma página no menu lateral. Os dados e a empresa são fictícios.")

def executiva(base):
    saudacao()
    ano = ano_selecionado()
    r = indicador(base, ano)
    st.title(f"Visão executiva | {ano}")
    a,b,c = st.columns(3)
    a.metric("Clientes ativos no fim do ano", numero(r.base_final))
    b.metric("Churn de clientes", percentual(r.churn_clientes_pct))
    c.metric("Faturamento líquido", reais(r.faturamento_liquido),
             delta=None if pd.isna(r.crescimento_yoy_pct) else percentual(r.crescimento_yoy_pct) + " vs. ano anterior")
    a,b,c = st.columns(3)
    a.metric("Saídas integrais", numero(r.saidas_integrais))
    b.metric("Churn de serviços", percentual(r.churn_produtos_pct))
    c.metric("MRR perdida total", reais(r.mrr_perdida_total))
    st.caption("As taxas de churn usam a coorte inicial. Saídas integrais e MRR perdida total incluem também adesões do próprio ano.")
    m = base["mensais"].loc[base["mensais"]["ano"] == ano]
    chart(px.line(m, x="mes", y="receita_mi", markers=True,
                  color_discrete_sequence=[AZUL], title="Faturamento líquido mensal",
                  labels={"mes":"Mês","receita_mi":"R$ milhões"}), "executiva_receita")
    chart(px.line(m,x="mes",y="churn_clientes_pct",markers=True,
                  color_discrete_sequence=[LARANJA],title="Churn mensal de clientes",
                  labels={"mes":"Mês","churn_clientes_pct":"Churn (%)"}),"executiva_churn")

def clientes(base):
    saudacao()
    ano = ano_selecionado()
    r = indicador(base, ano)
    st.title(f"Clientes e churn | {ano}")
    a,b,c = st.columns(3)
    a.metric("Novos clientes", numero(r.novos_clientes))
    b.metric("Saídas integrais", numero(r.saidas_integrais))
    c.metric("Saídas da carteira inicial", numero(r.saidas_da_base_inicial))
    motivos = base["motivos_ano"].loc[base["motivos_ano"]["ano"] == ano].sort_values("saidas_clientes")
    chart(px.bar(motivos,x="saidas_clientes",y="categoria_motivo",orientation="h",
                 title="Motivos declarados das saídas integrais",
                 labels={"saidas_clientes":"Clientes","categoria_motivo":"Motivo"},
                 color_discrete_sequence=[AZUL]),"clientes_motivos")
    st.subheader("Segmentação e exposição")
    if ano != 2026:
        st.info("A segmentação homologada por tipo, região e segmento está disponível somente para 2026. Selecione esse ano para consultá-la.")
        return
    grupos = {"Tipo de cliente": ("por_tipo_cliente_2026","tipo_cliente"),
              "Região": ("por_regiao_2026","regiao"),
              "Segmento": ("por_segmento_2026","segmento")}
    g = st.selectbox("Agrupar por", list(grupos), key="grupo_clientes")
    tabela,coluna = grupos[g]
    df = base["tabelas"][tabela].sort_values("churn_clientes_pct")
    chart(px.bar(df,x="churn_clientes_pct",y=coluna,orientation="h",
                 hover_data=["base_inicial","saidas_da_base_inicial","mrr_perdida_total"],
                 title=f"Churn de clientes por {g.lower()} — 2026",
                 labels={"churn_clientes_pct":"Churn (%)",coluna:g},
                 color_discrete_sequence=[VERDE]),"clientes_segmentos")

def produtos(base):
    saudacao()
    ano = ano_selecionado()
    st.title(f"Produtos e serviços | {ano}")
    f = base["financeiro_ano"].loc[base["financeiro_ano"]["ano"] == ano].sort_values("valor_liquido",ascending=False)
    total = f["valor_liquido"].sum()
    familia = st.selectbox("Família de serviço", ["Todas"]+f["familia"].tolist(),key="familia_produtos")
    recorte = f if familia == "Todas" else f.loc[f["familia"] == familia]
    a,b,c = st.columns(3)
    a.metric("Faturamento líquido — seleção", reais(recorte["valor_liquido"].sum()))
    b.metric("Valor recebido — seleção", reais(recorte["valor_recebido"].sum()))
    c.metric("Participação na receita do ano", percentual(100*recorte["valor_liquido"].sum()/total))
    chart(px.bar(recorte.sort_values("valor_liquido"),x="receita_mi",y="familia",
                 orientation="h",title="Receita líquida por família",
                 labels={"receita_mi":"R$ milhões","familia":"Família"},
                 color_discrete_sequence=[AZUL]),"produtos_financeiro")
    st.subheader("Cancelamento de serviços recorrentes")
    if ano != 2026:
        st.info("O detalhamento da taxa de churn por família está homologado para 2026.")
    elif familia == "Infraestrutura e cabeamento":
        st.info("Infraestrutura e cabeamento é um serviço pontual, fora da base de churn recorrente.")
    else:
        churn = base["familias"] if familia == "Todas" else base["familias"].loc[base["familias"]["familia"] == familia]
        chart(px.bar(churn,x="churn_produtos_pct",y="familia",orientation="h",
                     labels={"churn_produtos_pct":"Churn de serviços (%)","familia":"Família"},
                     title="Churn de serviços por família — 2026",color_discrete_sequence=[LARANJA]),"produtos_churn")
    st.caption("Faturamento por família inclui cobranças recorrentes e pontuais; o churn de serviços considera contratos recorrentes da coorte inicial.")

TABELAS = {
    "Indicadores anuais (2022–2026)": ("indicadores_anuais","historico"),
    "Indicadores mensais": ("indicadores_mensais","mes"),
    "Categorias de saída integral": ("categorias_clientes_ano","ano"),
    "Faturamento por família": ("financeiro_familia_ano","ano"),
    "Clientes por tipo (2026)": ("por_tipo_cliente_2026","2026"),
    "Clientes por região (2026)": ("por_regiao_2026","2026"),
    "Clientes por segmento (2026)": ("por_segmento_2026","2026"),
    "Churn por família (2026)": ("churn_familia_2026","2026"),
    "Churn por fidelidade (2026)": ("churn_fidelidade_2026","2026"),
    "Churn por pagamento (2026)": ("churn_pagamento_2026","2026"),
    "Motivos de saída integral (2022–2026)": ("motivos_clientes","historico"),
    "Satisfação e situação cadastral": ("satisfacao_status","historico"),
}
def formatar_tabela(df):
    """Transforma somente a apresentação, sem alterar as tabelas de cálculo."""
    df = df.copy()
    for c in df.columns:
        if c.endswith("_pct"):
            df[c] = df[c].map(lambda v: "—" if pd.isna(v) else percentual(v))
        elif c.startswith(("faturamento_", "mrr_", "valor_")) or c in ("saldo_nao_recebido","desconto","estorno"):
            if pd.api.types.is_numeric_dtype(df[c]):
                df[c] = df[c].map(lambda v: "—" if pd.isna(v) else reais(v))
        elif c != "ano" and pd.api.types.is_integer_dtype(df[c]):
            df[c] = df[c].map(numero)
    df.columns = [c.replace("_"," ").capitalize() for c in df.columns]
    return df

def tabelas(base):
    saudacao()
    st.title("Tabelas analíticas")
    escolha = st.selectbox("Selecione a tabela",list(TABELAS),key="tabela")
    nome,escopo = TABELAS[escolha]
    ano = ano_selecionado()
    df = base["tabelas"][nome].copy()
    if escopo == "ano":
        df = df.loc[df["ano"] == ano]
    elif escopo == "mes":
        df = df.loc[df["mes"].astype(str).str.startswith(str(ano))]
    if escopo == "2026":
        st.caption("Recorte fixo: 2026 (não depende do ano selecionado).")
    elif escopo == "historico":
        st.caption("Escopo histórico completo ou situação cadastral ao fim do período.")
    else:
        st.caption(f"Recorte selecionado: {ano}.")
    if nome in ("indicadores_anuais","indicadores_mensais"):
        tempo = "ano" if nome == "indicadores_anuais" else "mes"
        df = df[[tempo,"base_inicial","novos_clientes","saidas_integrais","base_final","churn_clientes_pct",
                 "churn_produtos_pct","faturamento_liquido","mrr_perdida_total"]]
    elif nome.startswith("por_"):
        primeira = {"por_tipo_cliente_2026":"tipo_cliente", "por_regiao_2026":"regiao", "por_segmento_2026":"segmento"}[nome]
        df = df[[primeira,"base_inicial","base_final","saidas_da_base_inicial",
                 "churn_clientes_pct","faturamento_liquido","mrr_perdida_total"]]
    st.table(formatar_tabela(df).reset_index(drop=True))

ESTATICOS = {
    "01 — Evolução da carteira":"01_evolucao_carteira.png",
    "02 — Faturamento anual":"02_faturamento_anual.png",
    "03 — Painel gerencial":"03_painel_gerencial.png",
    "04 — Churn anual":"04_churn_anual.png",
    "05 — Motivos de saída":"05_motivos_saida.png",
    "06 — PF/PJ: taxa e impacto":"06_pf_pj_taxa_impacto.png",
    "07 — Dispersão regional":"07_regioes_dispersao.png",
    "08 — Histograma de idade PF":"08_histograma_idade_pf.png",
    "09 — Histograma de permanência":"09_histplot_permanencia.png",
    "10 — KDE da mensalidade PF":"10_kde_mensalidade_pf.png",
    "11 — Jointplot de permanência e mensalidade":"11_jointplot_permanencia_mensalidade.png",
    "12 — Scatterplot de idade e mensalidade":"12_scatterplot_idade_mensalidade.png",
    "13 — Relplot por tipo":"13_relplot_por_tipo.png",
    "14 — Heatmap de correlação PF":"14_heatmap_correlacao_pf.png",
    "15 — Boxplot da mensalidade PF":"15_boxplot_mensalidade_pf.png",
    "16 — Violinplot por família PF":"16_violinplot_familias_pf.png",
    "17 — Satisfação":"17_barplot_satisfacao.png",
    "18 — Churn por família":"18_churn_familias.png",
    "19 — Receita por família":"19_receita_familias.png",
}
def graficos(base):
    saudacao()
    st.title("Galeria de visualizações")
    tecnologia = st.radio("Biblioteca",["Plotly","Matplotlib e Seaborn"],horizontal=True,key="biblioteca")
    if tecnologia == "Plotly":
        opcoes = {f"{n:02d} — {titulo}": n for n,(titulo,_) in GRAFICOS.items()}
        escolha = st.selectbox("Gráfico interativo",list(opcoes),key="plotly_galeria")
        n = opcoes[escolha]
        st.caption("Visualização original da Fase 04. Escopo fixado em cada gráfico; o filtro anual da barra lateral não altera esta galeria.")
        fig = construir_grafico(n,base)
        if n in (20,21,22):
            # A incorporação HTML mantém os quadros de animação e não depende de CDN.
            components.html(fig.to_html(full_html=True, include_plotlyjs=True,
                          auto_play=False,config={"displaylogo":False,"responsive":True}),
                          height=int(fig.layout.height or 530)+30,scrolling=True)
        else:
            st.plotly_chart(fig,width="stretch",theme=None,key=f"galeria_{n}",
                            config={"displaylogo":False,"responsive":True})
    else:
        opcoes = list(ESTATICOS)+["20 — Matplotlib: faturamento mensal por ano","21 — Seaborn: receita por família e ano"]
        escolha = st.selectbox("Gráfico estático",opcoes,key="estatico_galeria")
        if escolha in ESTATICOS:
            st.caption("Imagem original da Fase 03; preserva seu escopo analítico.")
            st.image(str(PASTA_DADOS/"graficos_fase03"/ESTATICOS[escolha]),width="stretch")
        else:
            ano = ano_selecionado()
            st.caption(f"Gráfico criado ao vivo para o ano {ano}, com st.pyplot().")
            fig,ax = plt.subplots(figsize=(10,4.7),layout="constrained")
            if escolha.startswith("20"):
                df = base["mensais"].loc[base["mensais"]["ano"]==ano]
                ax.plot(df["mes"],df["receita_mi"],marker="o",color=AZUL)
                ax.set_title(f"Faturamento mensal — {ano}")
                ax.set_xlabel("Mês")
                ax.set_ylabel("R$ milhões")
                ax.tick_params(axis="x",rotation=45)
            else:
                df = base["financeiro_ano"].loc[base["financeiro_ano"]["ano"]==ano].sort_values("receita_mi",ascending=False)
                sns.barplot(data=df,x="receita_mi",y="familia",color=VERDE,ax=ax)
                ax.set_title(f"Receita por família — {ano}")
                ax.set_xlabel("R$ milhões")
                ax.set_ylabel("")
            ax.grid(axis="x" if escolha.startswith("21") else "y",alpha=.2)
            sns.despine(ax=ax)
            st.pyplot(fig,width="stretch")
            plt.close(fig)

def relatorio(base):
    saudacao()
    ano = ano_selecionado()
    st.title(f"Relatório analítico | {ano}")
    texto = gerar_relatorio(base,ano)
    st.text(texto)
    st.download_button("Baixar relatório TXT",data=texto.encode("utf-8"),
                       file_name=f"Nexus_Telecom_Relatorio_{ano}.txt",
                       mime="text/plain",key="baixar_relatorio")

PAGINAS = {
    "Início": inicio,
    "Visão executiva": executiva,
    "Clientes e churn": clientes,
    "Produtos e serviços": produtos,
    "Tabelas": tabelas,
    "Gráficos": graficos,
    "Relatório": relatorio,
}

def main():
    st.sidebar.title("Nexus Telecom")
    st.sidebar.text_input("Seu nome",key="nome_usuario",max_chars=60)
    pagina = st.sidebar.radio("Navegação",list(PAGINAS),key="pagina")
    st.sidebar.selectbox("Ano de referência",list(range(2026,2021,-1)),key="ano_ref")
    st.sidebar.caption("O ano filtra os indicadores, produtos, clientes, tabelas anuais/mensais e relatório; os gráficos originais e as tabelas de escopo fixo mantêm seu recorte.")
    try:
        base = dados_em_cache()
    except FileNotFoundError as erro:
        st.error(f"Arquivo de dados não encontrado. Confira a pasta dados/. Detalhe: {erro.filename}")
        st.stop()
    PAGINAS[pagina](base)

if __name__ == "__main__":
    main()
