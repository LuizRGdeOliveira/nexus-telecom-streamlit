"""Os 22 gráficos da Fase 04, refatorados em funções reutilizáveis.
A única adaptação é retornar a figura em vez de exportá-la e chamá-la com fig.show().
"""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.figure_factory as ff
from plotly.subplots import make_subplots

AZUL = "#185A91"
VERDE = "#087F80"
LARANJA = "#C45B2A"
CINZA = "#64748B"
GRAFITE = "#22354A"
AZUL_CLARO = "#5599C3"
cores_status = {"Ativo":VERDE, "Cancelado":LARANJA}
cores_tipo = {"PF":AZUL,"PJ":VERDE}
cores_familia = {
    "Internet residencial":"#185A91", "Telefonia móvel":"#5599C3",
    "Telefonia fixa":"#708B9F", "TV e entretenimento":"#C45B2A",
    "Infraestrutura e cabeamento":"#64748B", "Conectividade corporativa":"#087F80",
    "Soluções digitais":"#8769A8"
}
cores_motivo = {"Concorrência":"#C45B2A","Preço":"#185A91","Qualidade":"#087F80",
                "Necessidade":"#5599C3","Atendimento":"#8769A8","Não informado":"#64748B"}
ordem_status = ["Ativo","Cancelado"]
config = {"displaylogo":False, "responsive":True}

def preparar_figura(fig, nome, altura=530):
    titulo = fig.layout.title.text or "Nexus Telecom"
    margem_superior = 155 if nome in ["16_go_eixo_duplo", "17_go_menu_churn", "21_go_frames", "22_corrida_barras"] else 110
    margem_inferior = 130 if nome in ["16_go_eixo_duplo", "20_px_animacao", "21_go_frames", "22_corrida_barras"] else 65
    fig.update_layout(template="plotly_white", height=altura, separators=",.",
                      font=dict(family="Arial",size=13,color=GRAFITE),
                      paper_bgcolor="white", plot_bgcolor="white",
                      margin=dict(l=55,r=40,t=margem_superior,b=margem_inferior),
                      title=dict(text=titulo+"<br><sup>Nexus Telecom | Dados sintéticos</sup>", x=0.03,xanchor="left",y=0.98,yanchor="top"),
                      hoverlabel=dict(bgcolor="white",font_color=GRAFITE))
    fig.update_xaxes(automargin=True)
    fig.update_yaxes(automargin=True)
    return fig


def grafico_01(base):
    """Dispersão: idade × mensalidade âncora PF."""
    pf = base["pf"]
    fig = px.scatter(pf,x="idade",y="mensalidade_ancora",color="status_final",
                     color_discrete_map=cores_status, opacity=0.35,
                     hover_data={"permanencia_meses":True,"mensalidade_ancora":":.2f","familia":True},
                     labels={"idade":"Idade (anos)","mensalidade_ancora":"Mensalidade âncora (R$)",
                             "status_final":"Status final","permanencia_meses":"Permanência (meses)","familia":"Família"},
                     title="Perfil de mensalidade e idade | clientes PF")
    fig.update_traces(marker=dict(size=6))
    return preparar_figura(fig,"01_px_scatter")

def grafico_02(base):
    """Linha: faturamento mensal e média móvel."""
    serie = base["serie"]
    fig = px.line(serie,x="competencia",y=["receita_mi","movel_mi"],
                  color_discrete_sequence=[AZUL_CLARO,AZUL],
                  title="Faturamento líquido mensal e média móvel de 3 meses",
                  labels={"competencia":"Competência","value":"R$ milhões","variable":"Série"})
    fig.data[0].name="Faturamento mensal"
    fig.data[1].name="Média móvel (3 meses)"
    fig.update_traces(hovertemplate="%{y:.2f} mi")
    fig.update_layout(hovermode="x unified",legend_title_text="")
    fig.update_xaxes(rangeslider_visible=True)
    return preparar_figura(fig,"02_px_linha",580)

def grafico_03(base):
    """Barras: motivos declarados de saída integral."""
    motivos = base["motivos"]
    fig = px.bar(motivos,x="saidas_clientes",y="categoria_motivo",orientation="h",
                 color="categoria_motivo",color_discrete_map=cores_motivo,
                 text="saidas_clientes",hover_data={"participacao_pct":":.2f"},
                 title="Motivos de saída integral de clientes | 2022–2026",
                 labels={"saidas_clientes":"Clientes","categoria_motivo":"Motivo",
                         "participacao_pct":"Participação (%)"})
    fig.update_yaxes(categoryorder="array",categoryarray=motivos["categoria_motivo"].tolist())
    fig.update_traces(textposition="outside",cliponaxis=False)
    fig.update_xaxes(range=[0,motivos["saidas_clientes"].max()*1.18])
    fig.update_layout(showlegend=False)
    return preparar_figura(fig,"03_px_motivos")

def grafico_04(base):
    """Pizza: composição da carteira cadastrada."""
    carteira_final = base["carteira_final"]
    fig = px.pie(carteira_final,names="status_final",values="clientes",color="status_final",
                 color_discrete_map=cores_status, title="Status final de todos os clientes cadastrados")
    fig.update_traces(textinfo="label+percent",hovertemplate="%{label}<br>Clientes: %{value:,}<extra></extra>")
    fig.update_layout(legend_title_text="Status")
    return preparar_figura(fig,"04_px_pizza")

def grafico_05(base):
    """Caixa: mensalidade âncora por status PF."""
    pf = base["pf"]
    fig = px.box(pf,x="status_final",y="mensalidade_ancora",color="status_final",
                 category_orders={"status_final":ordem_status},color_discrete_map=cores_status,
                 points="outliers",title="Mensalidade âncora por status | PF",
                 labels={"status_final":"Status final","mensalidade_ancora":"Mensalidade (R$)"})
    fig.update_layout(showlegend=False)
    return preparar_figura(fig,"05_px_box")

def grafico_06(base):
    """Histograma: permanência observada."""
    pf = base["pf"]
    fig = px.histogram(pf,x="permanencia_meses",color="status_final",
                       category_orders={"status_final":ordem_status}, color_discrete_map=cores_status,
                       nbins=14,histnorm="probability density",barmode="overlay",opacity=0.55,
                       title="Permanência observada de clientes PF",
                       labels={"permanencia_meses":"Permanência (meses)","status_final":"Status final"})
    fig.update_traces(xbins=dict(start=0,end=75,size=5))
    fig.update_yaxes(title_text="Densidade de probabilidade")
    return preparar_figura(fig,"06_px_hist")

def grafico_07(base):
    """Violino: distribuição por família de serviço âncora."""
    pf = base["pf"]
    fig = px.violin(pf,x="mensalidade_ancora",y="familia",color="familia",
                    color_discrete_map=cores_familia,box=True,points=False,
                    orientation="h",title="Mensalidades âncora por família | PF",
                    labels={"mensalidade_ancora":"Mensalidade âncora (R$)","familia":"Família"})
    fig.update_traces(spanmode="hard")
    fig.update_layout(showlegend=False)
    return preparar_figura(fig,"07_px_violin",580)

def grafico_08(base):
    """Distribuição: Figure Factory e curva KDE."""
    pf = base["pf"]
    grupos = []
    for status in ordem_status:
        grupos.append(pf[pf["status_final"]==status]["mensalidade_ancora"].dropna().tolist())

    fig = ff.create_distplot(grupos, ordem_status, bin_size=15, show_rug=False,
                             colors=[VERDE,LARANJA],histnorm="probability density")
    fig.update_layout(title="Histograma e KDE | mensalidade âncora PF",
                      xaxis_title="Mensalidade âncora (R$)",yaxis_title="Densidade",
                      legend_title_text="Status final")
    return preparar_figura(fig,"08_ff_distribuicao")

def grafico_09(base):
    """Scatter: exposição regional e perda financeira."""
    regioes = base["regioes"]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=regioes["churn_clientes_pct"],y=regioes["mrr_mil"],
                             mode="markers+text",text=regioes["regiao"],
                             textposition=["top left","top right","bottom left","top right","bottom right"],
                             marker=dict(size=19,color=regioes["base_inicial"],colorscale="Blues",
                                         showscale=True,colorbar=dict(title="Base inicial"),
                                         line=dict(color=GRAFITE,width=1)),
                             customdata=regioes[["base_inicial"]].to_numpy(),
                             hovertemplate="<b>%{text}</b><br>Churn: %{x:.2f}%<br>MRR perdida: R$ %{y:.2f} mil<br>Base inicial: %{customdata[0]:,.0f}<extra></extra>"))
    fig.update_layout(title="Churn e impacto financeiro por região | 2026",
                      xaxis_title="Churn da base inicial (%)",yaxis_title="MRR perdida total (R$ mil)")
    fig.update_xaxes(range=[5.5,8.8])
    fig.update_yaxes(range=[0,regioes["mrr_mil"].max()*1.22])
    return preparar_figura(fig,"09_go_scatter")

def grafico_10(base):
    """Linha: churn anual e anotação do pico."""
    anuais = base["anuais"]
    pico = anuais.sort_values("churn_clientes_pct",ascending=False).iloc[0]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=anuais["ano"],y=anuais["churn_clientes_pct"],
                             mode="lines+markers",name="Churn de clientes",
                             line=dict(color=LARANJA,width=3),marker=dict(size=9),
                             hovertemplate="Ano: %{x:.0f}<br>Churn: %{y:.2f}%<extra></extra>"))
    fig.add_annotation(x=pico["ano"],y=pico["churn_clientes_pct"],
                       text=f"Pico: {pico['churn_clientes_pct']:.2f}%".replace(".",","),
                       showarrow=True,arrowhead=2,ax=-45,ay=-45,font=dict(color=LARANJA))
    fig.update_layout(title="Taxa anual de churn de clientes",xaxis_title="Ano",
                      yaxis_title="Saídas da carteira inicial (%)")
    fig.update_xaxes(tickmode="array",tickvals=anuais["ano"].tolist())
    fig.update_yaxes(range=[0,anuais["churn_clientes_pct"].max()*1.35])
    return preparar_figura(fig,"10_go_churn")

def grafico_11(base):
    """Barras: receita por família."""
    financeiro = base["financeiro"]
    fig = go.Figure()
    cores = [AZUL if m=="Recorrente" else CINZA for m in financeiro["modalidade"]]
    fig.add_trace(go.Bar(x=financeiro["receita_mi"],y=financeiro["familia"],orientation="h",
                         marker_color=cores,text=financeiro["receita_mi"],
                         texttemplate="%{text:.2f}",textposition="outside",cliponaxis=False,
                         customdata=financeiro[["modalidade","valor_liquido"]].to_numpy(),
                         hovertemplate="<b>%{y}</b><br>%{customdata[0]}<br>Faturamento líquido: R$ %{customdata[1]:,.2f}<extra></extra>"))
    fig.update_layout(title="Faturamento líquido por família | 2026",
                      xaxis_title="R$ milhões — azul: recorrente · cinza: pontual")
    fig.update_xaxes(range=[0,financeiro["receita_mi"].max()*1.23])
    fig.update_yaxes(automargin=True)
    return preparar_figura(fig,"11_go_receita",580)

def grafico_12(base):
    """Pizza: participação da MRR perdida PF/PJ."""
    tipos = base["tipos"]
    fig = go.Figure(go.Pie(labels=tipos["tipo_cliente"],values=tipos["mrr_perdida_total"],
                            marker=dict(colors=[cores_tipo[t] for t in tipos["tipo_cliente"]]),
                            hole=0.40,textinfo="label+percent",
                            hovertemplate="%{label}<br>MRR perdida: R$ %{value:,.2f}<br>Participação: %{percent}<extra></extra>"))
    fig.update_layout(title="Participação nas mensalidades contratuais perdidas | 2026")
    return preparar_figura(fig,"12_go_pizza")

def grafico_13(base):
    """Boxplot: PF e PJ em escalas independentes."""
    observacoes = base["observacoes"]
    fig = make_subplots(rows=1,cols=2,subplot_titles=("Pessoas físicas","Pessoas jurídicas"),
                        horizontal_spacing=0.18)
    for i,tipo in enumerate(["PF","PJ"],start=1):
        grupo=observacoes[observacoes["tipo_cliente"]==tipo]
        fig.add_trace(go.Box(y=grupo["mensalidade_ancora"],name=tipo,marker_color=cores_tipo[tipo],
                             boxpoints="outliers",showlegend=False),row=1,col=i)
        fig.update_yaxes(title_text="Mensalidade âncora (R$)",row=1,col=i)
    fig.update_layout(title="Distribuição das mensalidades | PF × PJ (escalas independentes)")
    return preparar_figura(fig,"13_go_box")

def grafico_14(base):
    """Histograma: idades por status."""
    pf = base["pf"]
    fig=go.Figure()
    for status in ordem_status:
        idades=pf[pf["status_final"]==status]["idade"].dropna()
        fig.add_trace(go.Histogram(x=idades,name=f"{status} (n={len(idades)})",
                                  xbins=dict(start=18,end=88,size=5),
                                  histnorm="probability density",
                                  marker_color=cores_status[status],opacity=0.55))
    fig.update_layout(title="Distribuição etária de clientes PF por status final",
                      xaxis_title="Idade (anos)",yaxis_title="Densidade",
                      barmode="overlay")
    return preparar_figura(fig,"14_go_hist")

def grafico_15(base):
    """Violino: permanência observada por status."""
    pf = base["pf"]
    fig=go.Figure()
    for status in ordem_status:
        grupo=pf[pf["status_final"]==status]
        fig.add_trace(go.Violin(y=grupo["permanencia_meses"],name=status,
                                line_color=cores_status[status],box_visible=True,
                                meanline_visible=True,points=False,spanmode="hard"))
    fig.update_layout(title="Permanência observada por status final | clientes PF",
                      yaxis_title="Meses observados",xaxis_title="Status final")
    return preparar_figura(fig,"15_go_violin")

def grafico_16(base):
    """Eixo duplo, hover unificado e controle temporal."""
    mensais = base["mensais"]
    fig=make_subplots(specs=[[{"secondary_y":True}]])
    fig.add_trace(go.Bar(x=mensais["competencia"],y=mensais["receita_mi"],
                         name="Faturamento líquido",marker_color=AZUL_CLARO,
                         hovertemplate="R$ %{y:.2f} mi"),secondary_y=False)
    fig.add_trace(go.Scatter(x=mensais["competencia"],y=mensais["churn_clientes_pct"],
                             mode="lines+markers",name="Churn dos clientes",
                             line=dict(color=LARANJA,width=2.5),hovertemplate="%{y:.2f}%"),
                  secondary_y=True)
    fig.update_yaxes(title_text="Faturamento (R$ milhões)",rangemode="tozero",secondary_y=False)
    fig.update_yaxes(title_text="Churn mensal (%)",rangemode="tozero",showgrid=False,secondary_y=True)
    # Limite o eixo ao calendário da base: os seletores não podem incluir meses futuros.
    inicio = (mensais["competencia"].min() - pd.Timedelta(days=16)).strftime("%Y-%m-%d")
    fim = (mensais["competencia"].max() + pd.offsets.MonthEnd(0)).strftime("%Y-%m-%d")
    fig.update_xaxes(range=[inicio,fim], minallowed=inicio, maxallowed=fim,
                    rangeslider=dict(visible=True,range=[inicio,fim]), rangeselector=dict(buttons=[
        dict(count=6,label="6 meses",step="month",stepmode="backward"),
        dict(count=12,label="12 meses",step="month",stepmode="backward"),
        dict(step="all",label="Tudo")]))
    fig.update_layout(title="Faturamento e churn mensal | 2022–2026",hovermode="x unified",
                      legend=dict(orientation="h",y=1.13,x=0.0))
    return preparar_figura(fig,"16_go_eixo_duplo",650)

def grafico_17(base):
    """Menu interativo: escolher o indicador de churn."""
    anuais = base["anuais"]
    fig=go.Figure()
    indicadores=[("churn_clientes_pct","Clientes (coorte inicial)"),
                 ("churn_produtos_pct","Serviços recorrentes (carteira inicial)"),
                 ("churn_receita_pct","Receita recorrente (MRR inicial)")]
    for i,(campo,nome) in enumerate(indicadores):
        fig.add_trace(go.Scatter(x=anuais["ano"],y=anuais[campo],mode="lines+markers",
                                 name=nome,visible=(i==0),
                                 line=dict(color=[AZUL,LARANJA,VERDE][i],width=3),
                                 marker=dict(size=9),hovertemplate="Ano: %{x:.0f}<br>Taxa: %{y:.2f}%<extra></extra>"))
    botoes=[]
    for i,(campo,nome) in enumerate(indicadores):
        visibilidade=[i==j for j in range(len(indicadores))]
        botoes.append(dict(label=nome,method="update",args=[{"visible":visibilidade},
                                                           {"yaxis.title.text":nome+" (%)"}]))
    fig.update_layout(title="Compare as três taxas de churn | 2022–2026",
                      updatemenus=[dict(buttons=botoes,direction="down",x=0.0,y=1.17,xanchor="left")],
                      yaxis_title=indicadores[0][1]+" (%)",showlegend=False)
    fig.update_xaxes(tickmode="array",tickvals=anuais["ano"].tolist())
    fig.update_yaxes(range=[0,anuais[[c for c,n in indicadores]].max().max()*1.22])
    return preparar_figura(fig,"17_go_menu_churn",600)

def grafico_18(base):
    """Dashboard misto e sincronização temporal."""
    mensais = base["mensais"]
    motivos = base["motivos"]
    tipos = base["tipos"]
    fig=make_subplots(rows=2,cols=2,
        specs=[[{"type":"xy"},{"type":"xy"}],[{"type":"xy"},{"type":"domain"}]],
        subplot_titles=("Faturamento líquido mensal","Churn mensal da carteira inicial",
                        "Motivos de saída integral | 2022–2026","MRR perdida total | PF × PJ, 2026"),
        horizontal_spacing=0.16,vertical_spacing=0.19)
    fig.add_trace(go.Scatter(x=mensais["competencia"],y=mensais["receita_mi"],
                             mode="lines",line=dict(color=AZUL,width=2.7),name="Faturamento",
                             hovertemplate="R$ %{y:.2f} mi<extra></extra>"),row=1,col=1)
    fig.add_trace(go.Scatter(x=mensais["competencia"],y=mensais["churn_clientes_pct"],
                             mode="lines",line=dict(color=LARANJA,width=2.6),name="Churn",
                             hovertemplate="%{y:.2f}%<extra></extra>"),row=1,col=2)
    fig.add_trace(go.Bar(x=motivos["saidas_clientes"],y=motivos["categoria_motivo"],
                         orientation="h",marker_color=AZUL,text=motivos["saidas_clientes"],
                         textposition="outside",cliponaxis=False,name="Motivos",
                         hovertemplate="%{y}: %{x} clientes<extra></extra>"),row=2,col=1)
    fig.add_trace(go.Pie(labels=tipos["tipo_cliente"],values=tipos["mrr_perdida_total"],
                         marker=dict(colors=[cores_tipo[t] for t in tipos["tipo_cliente"]]),
                         hole=0.38,textinfo="label+percent",
                         hovertemplate="%{label}<br>R$ %{value:,.2f}<extra></extra>"),row=2,col=2)
    fig.update_xaxes(matches="x",row=1,col=2)
    fig.update_xaxes(tickformat="%Y",row=1,col=1)
    fig.update_xaxes(tickformat="%Y",row=1,col=2)
    fig.update_yaxes(title_text="R$ milhões",rangemode="tozero",row=1,col=1)
    fig.update_yaxes(title_text="Taxa (%)",rangemode="tozero",row=1,col=2)
    fig.update_xaxes(title_text="Clientes",range=[0,motivos["saidas_clientes"].max()*1.22],row=2,col=1)
    fig.update_yaxes(automargin=True,row=2,col=1)
    fig.update_layout(title="NEXUS TELECOM | Painel executivo de desempenho e retenção",
                      showlegend=False,hovermode="closest")
    return preparar_figura(fig,"18_dashboard_interativo",820)

def grafico_19(base):
    """Customdata e hovertemplate — churn de serviços."""
    familias = base["familias"]
    dados_extra = np.stack((familias["cancelamentos_base_inicial"],
                            familias["contratos_iniciais"]),axis=-1)
    fig = go.Figure(go.Bar(x=familias["churn_produtos_pct"],y=familias["familia"],
                            orientation="h",customdata=dados_extra,
                            marker_color=[LARANJA if v==familias["churn_produtos_pct"].max() else AZUL
                                          for v in familias["churn_produtos_pct"]],
                            text=familias["churn_produtos_pct"],texttemplate="%{text:.2f}%",
                            textposition="outside",cliponaxis=False,
                            hovertemplate="<b>%{y}</b><br>Churn: %{x:.2f}%<br>Cancelados da base inicial: %{customdata[0]:,.0f}<br>Contratos expostos: %{customdata[1]:,.0f}<extra></extra>"))
    fig.update_layout(title="Churn de serviços por família | carteira inicial de 2026",
                      xaxis_title="Taxa de churn (%)")
    fig.update_xaxes(range=[0,familias["churn_produtos_pct"].max()*1.23])
    fig.update_yaxes(automargin=True)
    return preparar_figura(fig,"19_customdata_hover",560)

def grafico_20(base):
    """Animação declarativa — motivos por ano."""
    motivos = base["motivos"]
    motivos_ano = base["motivos_ano"]
    ordem_motivos=motivos["categoria_motivo"].tolist()
    fig=px.bar(motivos_ano,x="saidas_clientes",y="categoria_motivo",orientation="h",
               color="categoria_motivo",color_discrete_map=cores_motivo,
               animation_frame="ano",animation_group="categoria_motivo",
               category_orders={"categoria_motivo":ordem_motivos},
               range_x=[0,motivos_ano["saidas_clientes"].max()*1.2],
               title="Evolução dos motivos de saída integral | ano a ano",
               labels={"saidas_clientes":"Clientes","categoria_motivo":"Motivo","ano":"Ano"})
    fig.update_yaxes(categoryorder="array",categoryarray=ordem_motivos)
    fig.update_layout(showlegend=False)
    return preparar_figura(fig,"20_px_animacao",640)

def grafico_21(base):
    """go.Frame e slider manual — faturamento mensal por ano."""
    anuais = base["anuais"]
    mensais = base["mensais"]
    anos=anuais["ano"].tolist()
    primeiro=mensais[mensais["ano"]==anos[0]]
    quadros=[]
    passos=[]
    for ano in anos:
        dados=mensais[mensais["ano"]==ano]
        quadros.append(go.Frame(name=str(ano),data=[go.Scatter(x=dados["mes_num"],
                              y=dados["receita_mi"],mode="lines+markers")],traces=[0]))
        passos.append(dict(label=str(ano),method="animate",
                           args=[[str(ano)],{"frame":{"duration":350,"redraw":True},
                                           "transition":{"duration":200},"mode":"immediate"}]))
    fig=go.Figure(data=[go.Scatter(x=primeiro["mes_num"],y=primeiro["receita_mi"],mode="lines+markers",
                                  line=dict(color=AZUL,width=3),marker=dict(size=8),
                                  hovertemplate="Mês: %{x}<br>R$ %{y:.2f} mi<extra></extra>")],
                  frames=quadros)
    fig.update_layout(title="Faturamento líquido mensal por ano | seleção temporal",
        sliders=[dict(active=0,steps=passos,currentvalue=dict(prefix="Ano: "),pad=dict(t=50))],
        updatemenus=[dict(type="buttons",direction="right",showactive=False,x=0,xanchor="left",y=1.05,yanchor="bottom",buttons=[
            dict(label="▶ Reproduzir",method="animate",args=[None,{"frame":{"duration":900,"redraw":True},"fromcurrent":True}]),
            dict(label="Pausar",method="animate",args=[[None],{"frame":{"duration":0,"redraw":False},"mode":"immediate"}])])],
        xaxis=dict(title="Mês",tickmode="array",tickvals=list(range(1,13)),
                   ticktext=["Jan","Fev","Mar","Abr","Mai","Jun","Jul","Ago","Set","Out","Nov","Dez"]),
        yaxis=dict(title="R$ milhões",range=[0,mensais["receita_mi"].max()*1.12]))
    return preparar_figura(fig,"21_go_frames",650)

def grafico_22(base):
    """Corrida de barras — faturamento anual por família."""
    anuais = base["anuais"]
    financeiro_ano = base["financeiro_ano"]
    anos=anuais["ano"].tolist()
    quadros=[]
    passos=[]
    for ano in anos:
        dados=financeiro_ano[financeiro_ano["ano"]==ano].sort_values("receita_mi")
        ordem=dados["familia"].tolist()
        quadros.append(go.Frame(name=str(ano),data=[go.Bar(x=dados["receita_mi"],y=ordem,
                        orientation="h",marker_color=[cores_familia[f] for f in ordem],
                        text=dados["receita_mi"])],traces=[0],
                        layout=go.Layout(yaxis=dict(categoryorder="array",categoryarray=ordem))))
        passos.append(dict(label=str(ano),method="animate",
                           args=[[str(ano)],{"frame":{"duration":500,"redraw":True},
                                           "transition":{"duration":250},"mode":"immediate"}]))
    primeiro=financeiro_ano[financeiro_ano["ano"]==anos[0]].sort_values("receita_mi")
    ordem=primeiro["familia"].tolist()
    fig=go.Figure(data=[go.Bar(x=primeiro["receita_mi"],y=ordem,orientation="h",
                              marker_color=[cores_familia[f] for f in ordem],
                              text=primeiro["receita_mi"],texttemplate="%{text:.2f}",
                              textposition="outside",cliponaxis=False,
                              hovertemplate="<b>%{y}</b><br>R$ %{x:.2f} mi<extra></extra>")],
                  frames=quadros)
    fig.update_layout(title="Corrida de barras | faturamento líquido por família",
        xaxis=dict(title="R$ milhões",range=[0,financeiro_ano["receita_mi"].max()*1.22]),
        yaxis=dict(categoryorder="array",categoryarray=ordem,automargin=True),
        sliders=[dict(active=0,steps=passos,currentvalue=dict(prefix="Ano: "),pad=dict(t=50))],
        updatemenus=[dict(type="buttons",direction="right",showactive=False,x=0,xanchor="left",y=1.05,yanchor="bottom",buttons=[
            dict(label="▶ Reproduzir",method="animate",args=[None,{"frame":{"duration":1000,"redraw":True},"fromcurrent":True}]),
            dict(label="Pausar",method="animate",args=[[None],{"frame":{"duration":0,"redraw":False},"mode":"immediate"}])])])
    return preparar_figura(fig,"22_corrida_barras",720)

GRAFICOS = {
    1: ('Dispersão: idade × mensalidade âncora PF', grafico_01),
    2: ('Linha: faturamento mensal e média móvel', grafico_02),
    3: ('Barras: motivos declarados de saída integral', grafico_03),
    4: ('Pizza: composição da carteira cadastrada', grafico_04),
    5: ('Caixa: mensalidade âncora por status PF', grafico_05),
    6: ('Histograma: permanência observada', grafico_06),
    7: ('Violino: distribuição por família de serviço âncora', grafico_07),
    8: ('Distribuição: Figure Factory e curva KDE', grafico_08),
    9: ('Scatter: exposição regional e perda financeira', grafico_09),
    10: ('Linha: churn anual e anotação do pico', grafico_10),
    11: ('Barras: receita por família', grafico_11),
    12: ('Pizza: participação da MRR perdida PF/PJ', grafico_12),
    13: ('Boxplot: PF e PJ em escalas independentes', grafico_13),
    14: ('Histograma: idades por status', grafico_14),
    15: ('Violino: permanência observada por status', grafico_15),
    16: ('Eixo duplo, hover unificado e controle temporal', grafico_16),
    17: ('Menu interativo: escolher o indicador de churn', grafico_17),
    18: ('Dashboard misto e sincronização temporal', grafico_18),
    19: ('Customdata e hovertemplate — churn de serviços', grafico_19),
    20: ('Animação declarativa — motivos por ano', grafico_20),
    21: ('go.Frame e slider manual — faturamento mensal por ano', grafico_21),
    22: ('Corrida de barras — faturamento anual por família', grafico_22),
}

def construir_grafico(numero, base):
    return GRAFICOS[numero][1](base)
