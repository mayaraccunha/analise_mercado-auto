import pandas as pd
import datetime

ARQUIVO_ENTRADA = 'dataset_hatches_massivo.csv'
ARQUIVO_LIMPO = 'dataset_hatches_clear.csv'
ANO_ATUAL = datetime.date.today().year

try:
    df = pd.read_csv(ARQUIVO_ENTRADA, sep=';')
    print(f"Dados carregados: {df.shape[0]} linhas brutas.")
except  FileNotFoundError:
    print("Arquivo não encontrado. Rode o scraper primeiro.")
    exit()

df['Preco'] = pd.to_numeric(df['Preco'], errors='coerce')
df['Ano'] = pd.to_numeric(df['Ano'], errors='coerce')
df['Km'] = pd.to_numeric(df['Km'], errors='coerce')

df.dropna(subset=['Preco', 'Ano'], inplace=True)

df['Km'] = df['Km'].fillna(0).astype(int)
df['Ano'] = df['Ano'].astype(int)

df.drop_duplicates(subset=['Link'], inplace=True)

df = df[df['Preco'] > 15000]

df = df[(df['Ano'] > 1900) & (df['Ano'] <= ANO_ATUAL + 1)]

df['Idade'] = ANO_ATUAL - df['Ano']

df['Km_por_Ano'] = df.apply(lambda x: x['Km'] if x['Idade'] == 0 else x ['Km'] / x['Idade'], axis=1).round(0)

def classificar_preco(preco):
    if preco < 40000: return 'Até 40k'
    elif 40000 <= preco <= 60000: return '40k - 60k (Alvo)'
    elif 60000 < preco <= 80000: return '60k - 80k'
    else: return 'Acima de 80k'

df['Faixa_Preco'] = df['Preco'].apply(classificar_preco)

print("\n--- ESTATÍSTICAS GERAIS ---")
print(df.describe().round(2))

print("\n--- PREÇO MÉDIO POR MODELO ---")
media_modelo = df.groupby('Modelo')['Preco'].mean().sort_values()
print(media_modelo)

print("\n--- OS 5 MELHORES CUSTO BENEFÍCIO (Teórico) ---")
top_oportunidades = df[
    (df['Ano'] >= 2016) &
    (df['Km'] < 80000) &
    (df['Preco'] <= 55000)
].sort_values(by='Preco')

if not top_oportunidades.empty:
    print(top_oportunidades[['Modelo', 'Ano', 'Preco', 'Km','Link' ]].head(5))
else:
    print("Nenhuma oportunidade 'perfeita' encontrada com esses filtros rigorosos.")

df.to_csv(ARQUIVO_LIMPO, index=False, sep=';', encoding='utf-8-sig')
print(f"\nArquivo tratado salvo em: {ARQUIVO_LIMPO}")