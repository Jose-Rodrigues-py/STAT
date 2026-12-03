import pandas as pd

sheets = pd.read_excel("data/leads.xlsx", sheet_name=None, dtype=str, keep_default_na=False)
print(list(sheets))                      # tab names
tracking = sheets["TRACKING"]
print(tracking.columns.tolist())

for col in tracking.columns:
    if col not in ['LEAD', 'EMAIL', 'CONTACTO', 'DATA', '1º CONTACTO', 'MARCAÇÃO', 'MOTIVO PERDA', 'COMENTÁRIO', 'DATA PRÓXIMA ACÇÃO']:
        print(f"{col}: {set(tracking[col])}\n")

""" Output:
w: {'Campo de Ourique', 'Cascais', 'Parque das Nações', 'Colégios', 'Porto - Matosinhos Sul', ' ', 'Restelo', 'Empresas', 'Campo Pequeno'}

Unnamed: 5: {'', 'Bootcamp - Julho', 'Teens', 'Bootcamps', 'Adultos', 'Bootcamp - Abril', 'Bootcamp - Agosto', 'ParK Alfragide', 'Colégios', 'Bootcamp - Junho', 'Outro', 'KIDS', 'Empresas', 'Kids', 'Bootcamp - Setembro'}

ORIGEM: {'', 'Email', 'TEL', 'Whatsapp', 'Google', 'REF', 'WI', 'Família/Amigos', 'Redes Sociais', 'Tel', 'Outro', 'EV', 'Ref', 'Wi'}

RESPONDEU?: {'', 'SIM'}

PROGRAMA: {'', 'ADULTOS', 'TIGERS', 'LEGENDS', 'YOGA', 'TEENS', 'KIDS', 'TINY TIGERS', 'KRAV', 'FITBOXE'}

TIPO: {'', 'INTRO', 'AULA', 'MAIS TARDE'}

INTRO REALIZADA?: {'', 'NÃO', 'SIM'}

FECHO: {'', 'NÃO', 'SIM'}

STATUS: {'CONVERTIDA', 'PERDIDA', 'EM MARCAÇÃO', 'NOVA', 'INVÁLIDA', 'INTRO NÃO REALIZADA', 'INTRO MARCADA', 'PRESENÇA POR CONFIRMAR', 'EM FECHO', 'A TENTAR CONTACTO'}

INVÁLIDA?: {'SIM', ''}

"""