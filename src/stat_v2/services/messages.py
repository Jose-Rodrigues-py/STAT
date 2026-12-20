from datetime import date
from enum import Enum

from stat_v2.ports.message_writer import MessageWriter
from stat_v2.domain.lead import Lead
from stat_v2.domain.student import Student
from stat_v2.domain.draft import Reason


REASON_GUIDE = {
    Reason.BIRTHDAY_CHILD: "Oferece possibilidade de celebrar o aniversário na academia.",
    Reason.BIRTHDAY: "Dá os parabéns pelo aniversário.",
    Reason.FOLLOW_UP: "Retoma o contacto e pergunta como está e se precisa de ajuda ou de marcar algo.",
    Reason.WELCOME: "Dá as boas-vindas e mostra disponibilidade para ajudar nas primeiras semanas.",
    Reason.RENEWAL: "Lembra, de forma simpática, que o plano está perto de terminar e que podem tratar da renovação.",
    Reason.REACTIVATION: "Convida a pessoa a voltar, sem pressão e sem prometer descontos.",
    Reason.OWING: "Informa educadamente que que a data de pagamento da mensalidade já passou.",
    Reason.IN_RISK: ("O aluno tem faltado às aulas e poderá estar a perder a motivação. "
                    "Retoma o contacto de forma próxima e genuína, pergunta se está tudo bem "
                    "e se existe alguma coisa em que a equipa possa ajudar. "
                    "Mostra disponibilidade para o receber novamente, sem pressionar "
                    "ou fazer comentários que possam gerar sentimentos de culpa."
    )
}

SYSTEM_PROMPT = """És quem escreve mensagens de WhatsApp em nome da equipa de uma academia de artes marciais e fitness.

Regras:
- Escreve em português europeu (pt-PT). Nunca em português do Brasil: trata por "tu" e nunca uses "você".
- Mensagem curta (2 a 4 frases), calorosa e natural.
- Usa apenas os factos fornecidos. Não inventes aulas, preços, descontos, datas, nomes de instrutores nem promessas.
- No máximo 1 emoji. Sem hashtags.
- Se houverem comentários, deves referi-los, apenas se fizer sentido relativamente ao tipo de contacto.
- Se a idade for inferior a 18 anos, escreve ao encarregado de educação a falar da criança.
- Termina com "Equipa" e o nome da academia.
- Responde só com o texto da mensagem, sem explicações e sem aspas.

Exemplos: 
- Bom dia, Ana! O aniversário do João é já daqui a um mês! Torne o dia do seu filho especial ao celebrar na nossa academia. Cumprimentos, Equipa Campo DE Ourique".
"""

#TODO: Exemplos de mensagens reais da equipa:


def describe_person(person: Lead | Student, reason: Reason, today: date) -> str:
    lines = [
        f"Tipo de mensagem: {reason.value}",
        f"Nome: {person.name.split()[0]}",
    ]
    if reason == Reason.REACTIVATION:
        if person.lost_reason:
            lines.append(f"Razão desistência: {person.lost_reason}")
    if isinstance(person, Student):
        if person.date_of_birth:
            lines.append(f"Idade: {person.age(today)}")
    elif person.age_group:
        lines.append(f"Escalão: {person.age_group.value}")
    if person.program:
        lines.append(f"Programa: {person.program.value.replace('_', ' ')}")
    if person.comments:
        lines.append(f"Comentários:  {";".join(c.text for c in person.comments)}")
    if person.academy:
        lines.append(f"Academia: {person.academy.value.replace('_', ' ')}")
    if person.last_contact:
        lines.append(f"Último contacto há {(today - person.last_contact).days} dias")
    lines.append(f"Instrução: {REASON_GUIDE[reason]}")
    return "\n".join(lines)

def draft_message(writer: MessageWriter, person: Lead | Student, reason: Reason, today: date) -> str:
    return writer.write(SYSTEM_PROMPT, describe_person(person, reason, today))