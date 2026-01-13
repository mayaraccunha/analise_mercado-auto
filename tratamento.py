import pandas as pd
import datetime

# --- CONFIGURAÇÕES ---
ARQUIVO_ENTRADA = 'dataset_hatches_massivo.csv' # Usando o arquivo novo
ARQUIVO_LIMPO = 'dataset_hatches_limpo.csv'
ANO_ATUAL = datetime.date.today().year
SUA_CARTA = 50000

# 1. CARREGAMENTO
try:
    df = pd.read_csv(ARQUIVO_ENTRADA, sep=';')
    print(f"Dados carregados: {df.shape[0]} linhas.")
except FileNotFoundError:
    print("Arquivo não encontrado. Rode o scraper massivo primeiro.")
    exit()

# 2. LIMPEZA BÁSICA (Números)
df['Preco'] = pd.to_numeric(df['Preco'], errors='coerce')
df['Ano'] = pd.to_numeric(df['Ano'], errors='coerce')
df['Km'] = pd.to_numeric(df['Km'], errors='coerce')

# Remove nulos cruciais
df.dropna(subset=['Preco', 'Ano'], inplace=True)
df['Km'] = df['Km'].fillna(0).astype(int)
df['Ano'] = df['Ano'].astype(int)

# Filtros de sanidade (remover lixo)
df = df[(df['Preco'] > 15000) & (df['Ano'] > 1990)]
df.drop_duplicates(subset=['Link'], inplace=True)

# 3. ENGENHARIA DE DADOS: EXTRAINDO O ESTADO
def limpar_estado(local):
    """
    Entrada: "Osasco, São Paulo" ou "Belo Horizonte, Minas Gerais"
    Saída: "São Paulo" ou "Minas Gerais"
    """
    if not isinstance(local, str): return 'Indefinido'
    
    # Se tiver vírgula, pega o que vem depois (geralmente é o estado)
    if ',' in local:
        return local.split(',')[-1].strip()
    else:
        # Se não tiver vírgula, assume que o texto inteiro é o local
        return local.strip()

df['Estado_Normalizado'] = df['Localizacao'].apply(limpar_estado)

# Cria uma flag booleana para facilitar filtrar SP depois
# Procura por "São Paulo" ou "SP" no texto
df['Eh_SP'] = df['Estado_Normalizado'].str.contains('São Paulo|SP', case=False, regex=True)

# Cálculo de Idade e Uso
df['Idade'] = ANO_ATUAL - df['Ano']
df['Km_por_Ano'] = df.apply(lambda x: x['Km'] if x['Idade'] == 0 else x['Km'] / x['Idade'], axis=1).round(0)

# 4. ANÁLISE 1: TABELA CRUZADA (MODELO x ESTADO)
print("\n" + "="*50)
print("DISTRIBUIÇÃO: MODELO x LOCALIZAÇÃO (TOP 10 LOCAIS)")
print("="*50)

# Cria tabela dinâmica (crosstab)
tabela_estados = pd.crosstab(df['Estado_Normalizado'], df['Modelo'])

# Adiciona uma coluna de 'Total' para ordenar
tabela_estados['Total'] = tabela_estados.sum(axis=1)
# Ordena pelos locais com mais carros e pega o Top 10
tabela_estados = tabela_estados.sort_values('Total', ascending=False).head(10)

print(tabela_estados)

# 5. ANÁLISE 2: TOP 5 OPORTUNIDADES (SOMENTE SP)
print("\n" + "="*50)
print(f"TOP 5 OPORTUNIDADES EM SÃO PAULO (Perto de R$ {SUA_CARTA/1000:.0f}k)")
print("="*50)

# Filtros: 
# 1. É de SP
# 2. Ano razoável (>= 2017)
# 3. Km baixo (< 90k)
# 4. Preço até 55k (Margem da carta)
top_sp = df[
    (df['Eh_SP'] == True) &
    (df['Ano'] >= 2017) &
    (df['Km'] < 90000) &
    (df['Preco'] <= (SUA_CARTA + 5000)) 
].sort_values(by=['Preco', 'Ano'], ascending=[True, False]) # Mais barato primeiro, depois mais novo

if not top_sp.empty:
    cols_visualizacao = ['Modelo', 'Preco', 'Ano', 'Km', 'Localizacao', 'Link']
    
    # Formatação para exibir bonitinho no terminal
    pd.set_option('display.max_colwidth', 100) # Para não cortar o link
    print(top_sp[cols_visualizacao].head(5).to_string(index=False))
else:
    print("Nenhuma oportunidade 'perfeita' encontrada em SP com esses filtros rigorosos.")
    print("Tente aumentar o limite de preço ou Km.")

# 6. EXPORTAÇÃO
df.to_csv(ARQUIVO_LIMPO, index=False, sep=';', encoding='utf-8-sig')
print(f"\nArquivo tratado salvo: {ARQUIVO_LIMPO}")