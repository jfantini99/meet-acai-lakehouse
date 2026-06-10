import os
import random
from pathlib import Path

import pandas as pd
from faker import Faker


RANDOM_SEED = 42
random.seed(RANDOM_SEED)
FAKER = Faker('pt_BR')

BASE_DIR = Path(__file__).resolve().parent
DADOS_DIR = BASE_DIR / 'dados'
DADOS_DIR.mkdir(exist_ok=True)


def gerar_produtos() -> pd.DataFrame:
    produtos = [
        ('P001', 'Açaí 300ml', 'Açaí', 9.90, 4.20),
        ('P002', 'Açaí 500ml', 'Açaí', 13.50, 5.80),
        ('P003', 'Açaí 700ml', 'Açaí', 17.90, 7.60),
        ('P004', 'Barca de Açaí 1L', 'Açaí', 24.90, 10.50),
        ('P005', 'Barca de Açaí 1,5L', 'Açaí', 34.90, 14.90),
        ('P006', 'Açaí com Granola', 'Açaí', 15.90, 6.80),
        ('P007', 'Granola', 'Complemento', 4.50, 1.80),
        ('P008', 'Leite Condensado', 'Complemento', 3.00, 1.10),
        ('P009', 'Morango', 'Complemento', 3.50, 1.40),
        ('P010', 'Banana', 'Complemento', 3.00, 1.10),
        ('P011', 'Paçoca', 'Complemento', 2.80, 1.00),
        ('P012', 'Chocolate', 'Complemento', 3.20, 1.20),
        ('P013', 'Mel', 'Complemento', 4.00, 1.50),
        ('P014', 'Copinho 300ml', 'Embalagem', 1.50, 0.60),
        ('P015', 'Canudo', 'Embalagem', 0.50, 0.18),
    ]
    return pd.DataFrame(
        produtos,
        columns=['id_produto', 'nome', 'categoria', 'preco_venda', 'custo_unitario'],
    )


def gerar_lojas() -> pd.DataFrame:
    lojas = [
        ('L001', f'Meet Açaí - {FAKER.last_name()}', 'loja_propria', 'Centro', 'Belo Horizonte'),
        ('L002', 'Carrefour Savassi', 'gondola', 'Savassi', 'Belo Horizonte'),
        ('L003', 'Carrefour Funcionários', 'gondola', 'Funcionários', 'Belo Horizonte'),
        ('L004', 'Carrefour Pampulha', 'gondola', 'Pampulha', 'Belo Horizonte'),
    ]
    return pd.DataFrame(
        lojas,
        columns=['id_loja', 'nome', 'tipo', 'bairro', 'cidade'],
    )


def gerar_vendas(produtos_df: pd.DataFrame, lojas_df: pd.DataFrame, n=8000) -> pd.DataFrame:
    # Gera um dataset realista com datas entre junho/2025 e maio/2026.
    start_date = pd.Timestamp('2025-06-01')

    datas = pd.Series(
        [start_date + pd.Timedelta(days=random.randint(0, 365)) for _ in range(n)],
        dtype='datetime64[ns]',
    )

    rows = []
    formas = ['Pix', 'Cartão de Crédito', 'Cartão de Débito', 'Dinheiro', 'Vale']
    for i in range(n):
        produto = produtos_df.sample(n=1).iloc[0]
        loja = lojas_df.sample(n=1).iloc[0]
        quantidade = random.randint(1, 4)
        valor_total = round(quantidade * produto['preco_venda'], 2)
        rows.append({
            'id_venda': f'V{i+1:05d}',
            'data_venda': datas.iloc[i].strftime('%Y-%m-%d'),
            'id_loja': loja['id_loja'],
            'id_produto': produto['id_produto'],
            'quantidade': quantidade,
            'valor_total': valor_total,
            'forma_pagamento': random.choice(formas),
        })

    df = pd.DataFrame(rows)

    # Injeção de problemas de qualidade propositais.
    df = injetar_nulos(df)
    df = injetar_datas_mistas(df)
    df = injetar_quantidades_negativas(df)
    df = injetar_valores_zero(df)
    df = injetar_id_loja_inconsistente(df)
    df = injetar_duplicatas(df)

    return df


def injetar_duplicatas(df: pd.DataFrame) -> pd.DataFrame:
    dup_count = max(1, int(len(df) * 0.03))
    indices = random.sample(range(len(df)), dup_count)
    df = pd.concat([df, df.iloc[indices].copy()], ignore_index=True)
    return df


def injetar_nulos(df: pd.DataFrame) -> pd.DataFrame:
    forma_idx = random.sample(range(len(df)), 160)
    quant_idx = random.sample(range(len(df)), 160)
    df.loc[forma_idx, 'forma_pagamento'] = None
    df.loc[quant_idx, 'quantidade'] = None
    return df


def injetar_datas_mistas(df: pd.DataFrame) -> pd.DataFrame:
    # Converte parte das datas para formato DD/MM/YYYY, mantendo outras no padrão ISO.
    idx = random.sample(range(len(df)), min(1200, len(df)))
    df.loc[idx, 'data_venda'] = pd.to_datetime(
        df.loc[idx, 'data_venda'], errors='coerce'
    ).dt.strftime('%d/%m/%Y')
    return df


def injetar_quantidades_negativas(df: pd.DataFrame) -> pd.DataFrame:
    idx = random.sample(range(len(df)), 150)
    df.loc[idx, 'quantidade'] = df.loc[idx, 'quantidade'].apply(lambda x: -abs(int(x)) if pd.notna(x) else x)
    return df


def injetar_valores_zero(df: pd.DataFrame) -> pd.DataFrame:
    idx = random.sample(range(len(df)), 100)
    df.loc[idx, 'valor_total'] = 0.0
    return df


def injetar_id_loja_inconsistente(df: pd.DataFrame) -> pd.DataFrame:
    aliases = [
        'LOJA 1', 'LOJA01', 'Meet Açaí Centro', 'Carrefour Savassi',
        'Carrefour- Savassi', 'CF Savassi', 'Gondola Pampulha', 'LJ-004'
    ]
    idx = random.sample(range(len(df)), 120)
    df.loc[idx, 'id_loja'] = random.choice(aliases)
    return df


def main() -> None:
    produtos_df = gerar_produtos()
    lojas_df = gerar_lojas()
    vendas_df = gerar_vendas(produtos_df, lojas_df, n=8000)

    produtos_df.to_csv(DADOS_DIR / 'produtos.csv', index=False)
    lojas_df.to_csv(DADOS_DIR / 'lojas.csv', index=False)
    vendas_df.to_csv(DADOS_DIR / 'vendas.csv', index=False)

    print('Arquivos gerados em:', DADOS_DIR)
    print('\nPrimeiras 5 linhas de produtos.csv')
    print(produtos_df.head().to_string(index=False))
    print('\nPrimeiras 5 linhas de lojas.csv')
    print(lojas_df.head().to_string(index=False))
    print('\nPrimeiras 5 linhas de vendas.csv')
    print(vendas_df.head().to_string(index=False))

    # Resumo dos problemas injetados.
    resumo = {
        'linhas_vendas': len(vendas_df),
        'duplicatas_detectadas': int(vendas_df.duplicated().sum()),
        'nulos_forma_pagamento': int(vendas_df['forma_pagamento'].isna().sum()),
        'nulos_quantidade': int(vendas_df['quantidade'].isna().sum()),
        'quantidades_negativas': int((vendas_df['quantidade'] < 0).sum()),
        'valor_total_zero': int((vendas_df['valor_total'] == 0).sum()),
        'datas_em_formato_misto': int(vendas_df['data_venda'].astype(str).str.contains('/', regex=False).sum()),
        'id_loja_inconsistentes': int((~vendas_df['id_loja'].isin(lojas_df['id_loja'])).sum()),
    }

    print('\nResumo dos problemas injetados:')
    for k, v in resumo.items():
        print(f' - {k}: {v}')


if __name__ == '__main__':
    main()
