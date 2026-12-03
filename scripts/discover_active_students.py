import pandas as pd

sheets = pd.read_excel("data/students_cascais.xlsx", sheet_name=None, dtype=str, keep_default_na=False)

active = sheets["ALUNOS ATIVOS"]

for col in active.columns:
    if col not in ['Início', ' ID', 'PIN', 'Letra', 'Aluno', 'Unnamed: 5', 15587.41, '#', 'DOB', 'Dias', 'Idade', 'Unnamed: 16', 'Família']:
        print(f"{col}: {set(active[col])}\n")

""" Output:

Unnamed: 8: {'', 'REVER', 'PACK PT', 'PACK AULAS', 'INSTRUTOR', 'PIF', 'Controlar', 'ESPECIAL'} # Payment type

Serviços A: {'', 'Tigers Avançados', 'Adultos', 'Kids Avançados', 'Krav', 'Kids Iniciados', 'Fitboxe', 'Legends', 'Teens', 'Blackbelts Kids', 'Tigers Iniciados', 'Tiny Tigers', 'Blackbelts'}

Serviço B: {'', 'Adultos', 'Krav', 'Fitboxe', 'PT'}

Serviço C: {''}

PROGRESSÃO: {'', 'Kids em Fevereiro'}  # a regular string, could be anything
"""