# Data Pilot

O Data Pilot é um projeto em Python para analisar dados de vendas por meio de um dashboard interativo e de um chat com dados. A interface apresenta métricas e receita mensal; o chat utiliza tool calling para selecionar ferramentas Python que realizam os cálculos.

## Tecnologias

- Python 3.13
- Pandas
- Streamlit
- Plotly
- OpenRouter
- OpenAI Python SDK
- python-dotenv

## Origem dos dados

Os dados originais vêm do repositório público:

https://github.com/namaca/data-pilot

O arquivo utilizado é `data/sales.csv`.

## Estrutura real

```text
.
├── data/
│   └── sales.csv
├── data_processed/
│   └── sales_clean.csv
├── src/
│   ├── app.py
│   ├── llm.py
│   ├── metrics.py
│   ├── preprocess.py
│   └── tools.py
├── tests/
│   └── test_data_pilot.py
├── docs/
│   ├── dashboard.png
│   └── chat.png
├── main.py
├── .env.example
├── .gitignore
└── README.md
```

## Instalação

Com Python 3.13 disponível:

```powershell
python -m pip install --break-system-packages pandas streamlit plotly python-dotenv openai
```

No ambiente configurado neste projeto, o executável usado foi:

```text
C:\Users\user\AppData\Roaming\uv\python\cpython-3.13.5-windows-x86_64-none\python.exe
```

## Configuração do OpenRouter

Copie `.env.example` para `.env` e configure:

```env
OPENROUTER_API_KEY=sua_chave_aqui
OPENROUTER_MODEL=openrouter/free
```

Substitua `sua_chave_aqui` por uma chave válida. O arquivo `.env` está listado no `.gitignore` e nunca deve ser versionado ou compartilhado.

## Executar o Streamlit

Comando padrão:

```powershell
streamlit run main.py
```

Com o executável Python 3.13.5:

```powershell
C:\Users\user\AppData\Roaming\uv\python\cpython-3.13.5-windows-x86_64-none\python.exe -m streamlit run main.py
```

Abrir o menu “Dashboard de Vendas” não faz chamadas à API de IA.

## Ferramentas de tool calling

O modelo pode selecionar estas oito ferramentas:

1. `obter_receita_total(categoria)`
2. `obter_pedidos_concluidos(categoria)`
3. `obter_ticket_medio(categoria)`
4. `obter_clientes_unicos(categoria)`
5. `obter_taxa_cancelamento(categoria)`
6. `obter_receita_media_por_cliente(categoria)`
7. `obter_receita_por_periodo(data_inicio, data_fim, categoria)`
8. `listar_categorias()`

Regra de ouro: **Python calcula, a IA apenas seleciona ferramentas e explica**. Os números são produzidos pelas funções Python e não devem ser inventados ou estimados pelo modelo.

## Melhoria adicional

Foi adicionada a métrica **receita média por cliente**, calculada pela receita dos pedidos concluídos dividida pela quantidade de clientes únicos concluídos.

## Correções recentes

As ferramentas do chat tratam argumentos opcionais de categoria como ausência de filtro quando o modelo envia `""`, `"Todas"`, `"todas"` ou `None`. Assim, essas chamadas consultam o DataFrame completo em vez de produzir resultados incorretos por um filtro vazio.

## Evidências de Teste e Funcionamento

### Dashboard de Vendas

![Dashboard de Vendas](docs/dashboard.png)

### Chat com os Dados

![Chat com os Dados](docs/chat.png)

Os valores validados e comprovados nas evidências são:

- **Receita Total:** R$ 653.416,96
- **Pedidos Concluídos:** 295
- **Ticket Médio:** R$ 2.214,97
- **Clientes Únicos:** 94
- **Taxa de Cancelamento:** 41,00%
- **Receita Média por Cliente:** R$ 6.951,24

O Chat com os Dados retornou exatamente o mesmo valor de receita total calculado pelo Python no Dashboard: **R$ 653.416,96**.

## Testes automatizados

Execute com Python 3.13.5:

```powershell
C:\Users\user\AppData\Roaming\uv\python\cpython-3.13.5-windows-x86_64-none\python.exe -m unittest discover -s tests -v
```
