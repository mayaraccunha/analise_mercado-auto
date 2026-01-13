# 🚗 Análise de Mercado Automotivo: Web Scraping & Data Analysis

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-orange)
![BS4](https://img.shields.io/badge/BeautifulSoup-Web%20Scraping-green)
![Status](https://img.shields.io/badge/Status-Concluído-brightgreen)

## 📋 Sobre o Projeto

Este projeto é uma ferramenta de **Engenharia e Análise de Dados** desenvolvida para automatizar a busca por veículos usados no Mercado Livre. O objetivo foi superar as limitações da busca manual, coletando dados massivos para identificar as melhores oportunidades de custo-benefício (focando em modelos Hatch como Onix, HB20 e Peugeot 208).

O sistema não apenas extrai os dados, mas aplica regras de negócio para limpar "sujeira" (como anúncios de entrada de financiamento) e gera visualizações estratégicas para tomada de decisão baseada em dados.

## 🎯 Objetivo de Negócio

Encontrar veículos que atendam aos seguintes critérios para uso de uma Carta de Crédito de Consórcio:
* **Budget:** Próximo de R$ 50.000.
* **Localização:** Prioritariamente São Paulo (SP).
* **Modelos:** Hatches populares com boa liquidez.
* **KPI Principal:** Encontrar a melhor relação *Ano de Fabricação x Quilometragem x Preço*.

## 🛠️ Tecnologias Utilizadas

* **Python 3:** Linguagem principal.
* **Requests & BeautifulSoup4:** Para requisições HTTP e extração de HTML (Web Scraping).
* **Regex (Expressões Regulares):** Para extração robusta de dados não estruturados (Ano e Km) em layouts dinâmicos.
* **Pandas:** Para manipulação, limpeza e transformação dos dados (ETL).
* **Matplotlib & Seaborn:** Para visualização de dados e geração de insights gráficos.

## ⚙️ Funcionalidades

### 1. Coleta de Dados (Web Scraping)
* **Paginação Inteligente:** Algoritmo que percorre múltiplas páginas do marketplace manipulando parâmetros de URL (`_Desde_X`).
* **Robustez:** Utilização de Regex para capturar Ano e Quilometragem independente das mudanças de classes CSS do site.
* **Delay Aleatório:** Implementação de pausas humanas para evitar bloqueios de IP.

### 2. Tratamento de Dados (ETL)
* **Limpeza:** Remoção de anúncios duplicados e valores inconsistentes (ex: preços abaixo de R$ 15k considerados como "entrada").
* **Normalização Geográfica:** Extração e padronização do Estado (UF) a partir de strings de localização complexas.
* **Engenharia de Atributos:** Criação de métricas como `Idade do Veículo` e `Km por Ano` para detectar carros com uso excessivo (ex: ex-táxis/Uber).

### 3. Visualização (Data Viz)
* **Mapa de Oportunidades (Scatter Plot):** Gráfico de dispersão cruzando *Preço vs. Km*, com destaque visual para a "Zona de Compra Ideal" (abaixo do teto orçamentário).
* **Comparativo Regional (Boxplot):** Análise de distribuição de preços entre SP e outros estados.

## 🚀 Como Executar

1. **Clone o repositório:**
   ```bash
   git clone [https://github.com/seu-usuario/seu-repositorio.git](https://github.com/seu-usuario/seu-repositorio.git)