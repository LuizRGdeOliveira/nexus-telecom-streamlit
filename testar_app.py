"""Testes reproduzíveis: python testar_app.py (sem iniciar um servidor)."""
from pathlib import Path
import pandas as pd
from streamlit.testing.v1 import AppTest
from dados import carregar_dados, PASTA_DADOS
from graficos import GRAFICOS, construir_grafico
from relatorio import gerar_relatorio, reais, percentual

def verificar(at, etapa):
    assert not at.exception, (etapa, [e.message for e in at.exception])

def main():
    d = carregar_dados()
    a = d["anuais"]
    assert a["ano"].tolist() == list(range(2022,2027))
    assert len(d["mensais"]) == 60
    assert d["observacoes"]["id_cliente"].nunique() == 10000
    assert (a.base_inicial + a.novos_clientes - a.saidas_integrais == a.base_final).all()
    assert ((100*a.saidas_da_base_inicial/a.base_inicial-a.churn_clientes_pct).abs() < 0.0001).all()
    assert len(list((PASTA_DADOS/"graficos_fase03").glob("*.png"))) == 19
    for ano in a.ano:
        f=d["financeiro_ano"].query("ano == @ano").valor_liquido.sum()
        r=a.query("ano == @ano").iloc[0]
        assert abs(f-r.faturamento_liquido)<.10
        assert reais(r.faturamento_liquido) in gerar_relatorio(d,ano)
    for n in GRAFICOS:
        fig = construir_grafico(n,d)
        assert len(fig.data)>0
        if n in (20,21,22): assert len(fig.frames)==5
        # Verifica que há uma figura serializável, incluindo quadros de animação.
        assert len(fig.to_json())>0
    print("OK: dados, 22 figuras e relatórios de cinco anos.")
    at = AppTest.from_file(str(Path(__file__).with_name("app.py")),default_timeout=60).run()
    verificar(at,"Início")
    assert at.title[0].value == "Nexus Telecom"
    assert not any("Olá," in str(x.value) for x in at.markdown)
    at.sidebar.text_input[0].set_value("Luiz").run()
    paginas = at.sidebar.radio[0].options
    for pagina in paginas[1:]:
        at.sidebar.radio[0].set_value(pagina).run()
        verificar(at,pagina)
        assert any("Olá, Luiz!" in str(x.value) for x in at.markdown), pagina
        assert at.session_state["nome_usuario"] == "Luiz"
    at.sidebar.radio[0].set_value("Visão executiva").run()
    for ano in range(2022,2027):
        at.sidebar.selectbox[0].set_value(ano).run()
        verificar(at,ano)
        r=a.query("ano == @ano").iloc[0]
        assert at.metric[1].value == percentual(r.churn_clientes_pct)
        assert at.metric[2].value == reais(r.faturamento_liquido)
    at.sidebar.radio[0].set_value("Clientes e churn").run()
    for grupo in at.selectbox(key="grupo_clientes").options:
        at.selectbox(key="grupo_clientes").set_value(grupo).run()
        verificar(at,grupo)
    at.sidebar.radio[0].set_value("Produtos e serviços").run()
    for familia in at.selectbox(key="familia_produtos").options:
        at.selectbox(key="familia_produtos").set_value(familia).run()
        verificar(at,familia)
    at.sidebar.radio[0].set_value("Tabelas").run()
    for escolha in at.selectbox(key="tabela").options:
        at.selectbox(key="tabela").set_value(escolha).run()
        verificar(at,escolha)
        assert len(at.table)==1
    at.sidebar.radio[0].set_value("Gráficos").run()
    for escolha in at.selectbox(key="plotly_galeria").options:
        at.selectbox(key="plotly_galeria").set_value(escolha).run()
        verificar(at,escolha)
    at.radio(key="biblioteca").set_value("Matplotlib e Seaborn").run()
    for escolha in at.selectbox(key="estatico_galeria").options:
        at.selectbox(key="estatico_galeria").set_value(escolha).run()
        verificar(at,escolha)
    at.sidebar.radio[0].set_value("Relatório").run()
    for ano in range(2022,2027):
        at.sidebar.selectbox[0].set_value(ano).run()
        verificar(at,ano)
        assert at.text[0].value == gerar_relatorio(d,ano)
        assert len(at.get("download_button"))==1
    print("OK: 7 páginas, sessão, 5 anos, 3 agrupamentos, famílias, 12 tabelas, 43 opções de galeria e relatório.")
if __name__=="__main__":
    main()
