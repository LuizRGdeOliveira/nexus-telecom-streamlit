# Nexus Telecom — Inteligência de Negócios

Projeto didático de análise e visualização de dados em Python, desenvolvido
sobre dados integralmente fictícios de uma operadora de telecomunicações,
com série de 2022 a 2026. Esta é a versão de referência do professor,
preparada para publicação na Fase 06.

## Funcionalidades

- Início, seis indicadores executivos e filtros de ano;
- análise de clientes, churn, produtos e serviços;
- 12 opções de tabelas estáticas;
- 22 gráficos Plotly, incluindo três animações;
- 19 imagens Matplotlib/Seaborn e dois gráficos estáticos dinâmicos;
- nome em sessão, saudação e download dos relatórios TXT em UTF-8.

A navegação ocorre pelo menu lateral; os gráficos e tabelas de recorte
fixo conservam o escopo original, indicado na interface.

## Estrutura do repositório

```text
app.py
dados.py
graficos.py
relatorio.py
testar_app.py
requirements.txt
README.md
.gitignore
.gitattributes
.streamlit/
    config.toml
dados/
    resultados_fase02/
    tratada_fase02/
    graficos_fase03/
```

Os CSVs e imagens fazem parte da aplicação. Mantenha a estrutura, os nomes
e a capitalização dos caminhos. Não substitua o requirements.txt pelo
pip freeze do seu computador: o projeto fixa as dependências diretas
homologadas na Fase 05.

## Pré-requisitos e execução local

Utilize Python 3.12. No PowerShell, a partir da pasta que contém app.py:

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

A primeira instrução deve mostrar Python 3.12.x. Não é necessário ativar
o ambiente virtual: os comandos seguintes usam diretamente seu interpretador.

Linux/macOS:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Abra http://localhost:8501. Use Ctrl+C no terminal para encerrar.
Se o navegador traduzir os títulos automaticamente, selecione o idioma
original para preservar termos técnicos como churn.

## Testes

No Windows:

```powershell
.\.venv\Scripts\python.exe testar_app.py
```

No Linux/macOS: `.venv/bin/python testar_app.py`.

O teste verifica a série histórica, consistência de indicadores,
22 figuras Plotly, navegação, estado da sessão, filtros, tabelas e relatórios.
O teste automatizado não substitui a inspeção visual dos controles.

## Publicação no GitHub

Esta pasta contém o conteúdo que deverá ficar na **raiz** do repositório.
Não envie o ZIP como único arquivo nem inclua uma pasta extra envolvendo os
arquivos de entrada. Inclua .streamlit/config.toml, .gitignore e .gitattributes
(os arquivos iniciados por ponto podem estar ocultos).

Nome sugerido para o repositório: nexus-telecom-streamlit.
Branch sugerida: main.
O repositório ainda não foi criado por este pacote. A visibilidade deverá
ser escolhida pelo professor: código completo e dados sintéticos são o
gabarito. Se for público, o código poderá ser consultado por qualquer pessoa.

O .gitignore exclui o ambiente virtual, cache, credenciais, arquivos ZIP
e evidências privadas. Não inclua arquivos pessoais, chaves ou tokens.
Se enviar arquivos pelo navegador do GitHub, selecione somente os arquivos
deste pacote; não conte com o .gitignore para filtrar uma seleção manual.

## Configuração do deploy (próxima etapa)

- Plataforma: Streamlit Community Cloud.
- Repositório: o repositório GitHub criado pelo professor.
- Branch: main (se adotada).
- Main file path: app.py.
- Python: 3.12, selecionado nas configurações avançadas.
- Dependências: requirements.txt.
- Secrets: não utiliza credenciais ou APIs externas.

A aplicação e os arquivos estão preparados para publicação. A URL e o
deploy ainda serão criados e homologados posteriormente.

Documentação oficial:
- https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/file-organization
- https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies
- https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy

## Dados e regras analíticas

Empresa e dados são sintéticos. Não representam clientes ou contratos
reais. O nome digitado serve para a saudação durante a sessão e não é
gravado em banco. A aplicação não precisa de credenciais.

A taxa de churn utiliza a carteira inicial como coorte; saídas integrais
e MRR perdida total incluem também adesões no período. Os serviços pontuais
não participam do churn recorrente. As segmentações detalhadas são de 2026.
