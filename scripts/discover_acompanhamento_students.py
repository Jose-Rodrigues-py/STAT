import pandas as pd

sheets = pd.read_excel("data/students_cascais.xlsx", sheet_name=None, dtype=str, keep_default_na=False)

active = sheets["ACOMPANHAMENTO"]

for col in active.columns:
    if col not in ['ACOMPANHAMENTO DE ALUNOS', 'Unnamed: 1', 'Unnamed: 2', 'Unnamed: 3', 'Unnamed: 6', 'Unnamed: 7', 'Unnamed: 8', 'Unnamed: 10', 'NOVOS ATIVOS SEM REGISTO', 'Programa principal', ]:
        print(f"{col}: {set(active[col])}\n")


""" Output:
Unnamed: 4: {'', 'LD', 'LG'} # tab name: Add on

Unnamed: 5: {'', 'SR. CESAR', 'PROF. RÉCIO', 'ME. MONTEIRO', 'PROF. MANAIA', 'PROF. HUERTA', 'SR. AFONSO', 'PROF. SANTOS', 'SRTA. HUERTA'} # tab name: 'Instrutor principal'

Unnamed: 9: {'', 'Risco', 'Estável', 'Muito bem', 'Atenção'} # tab name: 'Situação'

Unnamed: 11: {'', 'LIGAR'} # tab name: 'Próxima ação'

Unnamed: 12: {''} # tab name: 'Prazo'

Unnamed: 13: {''}

"""