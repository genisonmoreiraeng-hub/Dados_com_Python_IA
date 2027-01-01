
# 🚀 Data Pilot — Painel Inteligente de Análise de Vendas

<p align="center">
  Um painel de vendas interativo com análise de dados em Python e inteligência artificial.
</p>

## 📌 Sobre o projeto

O **Data Pilot** é uma aplicação desenvolvida em Python que permite analisar dados de vendas por meio de um dashboard interativo e de um assistente de inteligência artificial.

A aplicação combina análise de dados com interação em linguagem natural, permitindo que o usuário consulte indicadores comerciais fazendo perguntas diretamente ao chat.

O principal conceito do projeto é simples:

**O Python calcula. A inteligência artificial interpreta e explica.**

Dessa forma, os resultados apresentados são baseados em cálculos reais, realizados diretamente sobre a base de vendas.

## 🎯 Funcionalidades

### 📊 Dashboard de vendas

- Visualização da receita total.
- Quantidade de pedidos concluídos.
- Cálculo do ticket médio.
- Quantidade de clientes únicos.
- Receita por mês.
- Filtro de vendas por categoria.
- Gráficos interativos.

### 🤖 Chat inteligente

- Perguntas em português sobre os dados.
- Identificação automática da ferramenta necessária.
- Execução de funções Python para consultar métricas.
- Respostas baseadas nos resultados calculados.
- Integração com modelos de IA através do OpenRouter.

## 🛠️ Tecnologias utilizadas

| Tecnologia | Aplicação |
|---|---|
| Python | Linguagem principal |
| Pandas | Tratamento e análise de dados |
| Streamlit | Interface do dashboard |
| Plotly | Visualizações e gráficos |
| OpenRouter | Integração com modelos de IA |
| Python-dotenv | Gerenciamento de variáveis de ambiente |
| Git e GitHub | Versionamento e hospedagem |

## 📂 Estrutura do projeto

```text
data-pilot/
│
├── data/
│   ├── sales.csv
│   └── sales_clean.csv
│
├── src/
│   ├── data_processing.py
│   ├── metrics.py
│   ├── dashboard.py
│   ├── ai_client.py
│   └── tools.py
│
├── tests/
│   ├── test_data_processing.py
│   └── test_metrics.py
│
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

*Estrutura ilustrativa: os nomes e caminhos deverão corresponder aos arquivos efetivamente criados no projeto.*

## ⚙️ Instalação e configuração

### 1. Clonar o repositório

```bash
git clone https://github.com/SEU-USUARIO/data-pilot.git
cd data-pilot
```

### 2. Criar ambiente virtual

```bash
python -m venv venv
```

Ativar no Windows:

```bash
venv\Scripts\activate
```

### 3. Instalar dependências

```bash
pip install -r requirements.txt
```

### 4. Configurar a API

Crie uma conta em:

https://openrouter.ai/

Copie o arquivo de exemplo:

```bash
copy .env.example .env
```

Configure sua chave no arquivo `.env`:

```env
OPENROUTER_API_KEY=sua_chave_aqui
OPENROUTER_MODEL=openrouter/free
```

**Importante:** nunca publique seu arquivo `.env` ou compartilhe sua chave de API.

### 5. Executar a aplicação

```bash
streamlit run app.py
```

A aplicação será disponibilizada localmente pelo Streamlit.

## 🧠 Como funciona a inteligência artificial?

O Data Pilot utiliza chamadas de ferramentas (*Tool Calling*).

Quando o usuário faz uma pergunta, o modelo identifica qual função Python precisa ser executada.

Exemplo:

**Pergunta:**

"Qual foi a receita total das vendas concluídas?"

**Processamento:**

1. O modelo identifica a ferramenta de receita total.
2. O backend executa a função Python correspondente.
3. O Pandas processa os dados.
4. O resultado calculado é enviado ao modelo.
5. A IA apresenta uma explicação em linguagem natural.

A inteligência artificial não realiza os cálculos financeiros. Ela utiliza os resultados retornados pelas ferramentas Python.

## 📈 Melhorias implementadas

Como evolução do desafio original, foi planejada a inclusão de novas funcionalidades, como:

- Receita média por cliente.
- Análise das cidades com maior volume de vendas.
- Consultas por períodos específicos.
- Novos indicadores comerciais.

*Manter nesta seção somente as melhorias que estiverem efetivamente implementadas.*

## 🔐 Segurança

O projeto adota boas práticas de segurança:

- Chaves de API armazenadas em variáveis de ambiente.
- Arquivo `.env` protegido pelo `.gitignore`.
- Arquivo `.env.example` disponibilizado como modelo.
- Validação das ferramentas e parâmetros recebidos.
- Separação entre cálculos Python e respostas da IA.

## 🖼️ Demonstração

### Dashboard

*Adicionar aqui uma captura de tela do painel de vendas.*

### Chat inteligente

*Adicionar aqui uma captura de tela de uma conversa respondida pelo Data Pilot.*

## 📚 Aprendizados

Durante o desenvolvimento deste projeto, foram praticados conceitos de:

- Manipulação e tratamento de dados com Pandas.
- Criação de dashboards interativos.
- Visualização de dados com Plotly.
- Desenvolvimento de aplicações com Streamlit.
- Integração com APIs de inteligência artificial.
- Chamadas de ferramentas com modelos de linguagem.
- Organização e versionamento de projetos com Git e GitHub.

## 👨‍💻 Autor

Desenvolvido como projeto prático de aprendizado durante a formação na **DIO — Digital Innovation One**.

**GitHub:** https://github.com/SEU-USUARIO

---

⭐ Se este projeto foi útil para você, deixe uma estrela no repositório!
