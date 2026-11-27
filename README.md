# Data Pilot — Painel e Chat de Transações

Projeto final desenvolvido para o Bootcamp Santander na DIO (**Data Pilot - Análise Inteligente de Dados com Agentes de IA
**).

O **Data Pilot** é uma aplicação web em Python que une um painel interativo de transações com um agente de IA conversacional usando **Function Calling** via OpenRouter — seguindo a regra de ouro: **o Python calcula todas as métricas e a IA apenas interpreta e explica os resultados em português**.

> **Aplicação no ar (Streamlit Cloud):** `[https://bartguitar-dio-projeto-final-bootcamp-santander-data-app-b8lj1p.streamlit.app/]`

---

## 📊 O que o Data Pilot faz

A aplicação possui dois menus principais na barra lateral:

1. **📊 Painel de Vendas**
   - Cards de indicadores gerais: **Transações**, **Clientes únicos**, **Volume (R$)**, **Ticket médio (R$)** e **Média por cliente (R$)**.
   - Filtro por categoria na barra lateral.
   - Gráficos interativos com Plotly: volume por categoria, evolução mensal e volume por região.
   - Upload opcional de um novo CSV no mesmo formato para análise imediata.

2. **💬 Conversa com os Dados**
   - Chat em linguagem natural conectado ao OpenRouter (`openrouter/free` por padrão).
   - O modelo escolhe automaticamente qual função Python chamar para responder com os números exatos do conjunto de dados carregado.

---

## 🗂️ Origem dos dados e estrutura do projeto

Os dados vêm do arquivo `transacoes.csv`, uma base fictícia de transações financeiras com colunas como `transacao_id`, `cliente_id`, `data`, `valor`, `categoria`, `tipo`, `faixa_etaria` e `regiao`. Na carga, a função `clean_data` trata datas inválidas, valores nulos ou negativos, espaços/capitalização em categorias e registros duplicados.

```text
.
├── app.py              # Interface Streamlit (dois menus, filtros, gráficos e chat)
├── src/
│   ├── analise.py      # Limpeza dos dados, métricas e gráficos Plotly
│   └── agente.py       # Integração com OpenRouter e definição das ferramentas (Function Calling)
├── assets/             # Capturas de tela do painel e do chat
├── transacoes.csv      # Base de dados fictícia
├── requirements.txt    # Dependências do projeto
├── .env.example        # Modelo das variáveis de ambiente
└── .gitignore          # Protege .env e .venv contra versionamento
```

---

## 🤖 Ferramentas disponíveis para a IA

No arquivo `src/agente.py`, o modelo tem acesso às seguintes ferramentas:

| Ferramenta | O que faz | Parâmetros |
|---|---|---|
| `indicators` | Retorna total de transações, clientes únicos, volume total, ticket médio e média por cliente | — |
| `categories` | Retorna o volume total em R$ agrupado por categoria | — |
| `months` | Retorna volume em R$ e quantidade de transações por mês | — |
| `pix_share` | Retorna o percentual de transações via Pix em cada mês | — |
| `regions` | Retorna o volume total em R$ agrupado por região | — |
| `filter_metrics` | Calcula os indicadores filtrando por região e/ou período | `regiao`, `data_inicio`, `data_fim` |

---

## 🚀 Melhorias implementadas além da base

- **Novas métricas:** contagem de clientes únicos (`clientes_unicos`) e volume médio por cliente (`volume_medio_cliente_brl`) sincronizados entre painel e chat.
- **Novo gráfico:** volume total agrupado por região (`by_region`).
- **Novas intenções no chat:** ferramenta `regions` e ferramenta `filter_metrics` com parâmetros opcionais de região e intervalo de datas.
- **Navegação e filtros:** separação em dois menus (`Painel de Vendas` e `Conversa com os Dados`) e filtro lateral por categoria.

---

## ⚙️ Como rodar localmente

### 1. Clone o repositório e crie o ambiente virtual

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure as variáveis de ambiente

Copie o arquivo `.env.example` para `.env` e preencha sua chave gratuita do [OpenRouter](https://openrouter.ai/):

```bash
cp .env.example .env
```

```env
OPENROUTER_API_KEY=sua-chave-aqui
OPENROUTER_MODEL=openrouter/free
```

### 3. Execute a aplicação

```bash
streamlit run app.py
```

---

## 📸 Prints do projeto

### Painel de Vendas
![Painel de Vendas — Visão geral e métricas](assets/painel_1.png)
![Painel de Vendas — Gráficos](assets/painel_2.png)

### Conversa com os Dados
![Conversa com os Dados](assets/chat.png)

## 👤 Autor

Desenvolvido por **[Adriel Bart]**  
*Estudante da DIO*  
- [LinkedIn](www.linkedin.com/in/adriel-bart-machado-89245010b)  
- [GitHub](https://github.com/bartguitar/dio-projeto-final-bootcamp-santander-data-pilot.git)
