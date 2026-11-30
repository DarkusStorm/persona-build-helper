import os

from data.database import DB_PATH, init_db
from models import (
    Equipamento,
    Game,
    PartyMember,
    Persona,
    PersonaSkill,
    Skill,
)


def resetar_banco() -> None:
    """Remove o banco anterior (se existir) e recria as tabelas limpas."""
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    init_db(DB_PATH)


def obter_ou_criar_skill(dados_skill: dict) -> int:
    """Evita duplicar skills compartilhadas entre vários personagens."""
    existente = Skill.buscar_por_nome(dados_skill["nome_en"])
    if existente:
        return existente["id"]

    skill_id = Skill.criar(
        nome_en=dados_skill["nome_en"],
        nome_pt=dados_skill["nome_pt"],
        descricao_en=dados_skill.get("descricao_en"),
        descricao_pt=dados_skill.get("descricao_pt"),
        custo=dados_skill.get("custo"),
        elemento=dados_skill.get("elemento"),
    )
    assert skill_id is not None
    return skill_id


def obter_ou_criar_equipamento(game_id: str, dados_equip: dict) -> int:
    existente = Equipamento.buscar_por_nome(game_id, dados_equip["nome_en"])
    if existente:
        return existente["id"]

    equip_id = Equipamento.criar(
        game_id=game_id,
        categoria=dados_equip["categoria"],
        nome_en=dados_equip["nome_en"],
        nome_pt=dados_equip["nome_pt"],
        atributos=dados_equip.get("atributos"),
        como_obter_en=dados_equip.get("como_obter_en"),
        como_obter_pt=dados_equip.get("como_obter_pt"),
    )
    assert equip_id is not None
    return equip_id


def popular_jogo(game_id: str, titulo: str, elenco: list[dict]) -> None:
    """Insere um jogo e toda a cadeia de membros, personas, skills e equipamentos."""
    Game.criar(game_id, titulo)

    for membro in elenco:
        member_id = PartyMember.criar(
            game_id=game_id,
            nome=membro["nome"],
            tipo_equipamento=membro["tipo_equipamento"],
        )
        assert member_id is not None

        # Cadastra as Personas e suas respectivas Skills
        for persona_data in membro.get("personas", []):
            persona_id = Persona.criar(
                party_member_id=member_id,
                nome=persona_data["nome"],
                arcana=persona_data["arcana"],
                estagio=persona_data.get("estagio", 1),
            )
            assert persona_id is not None

            for skill_entry in persona_data.get("skills", []):
                skill_id = obter_ou_criar_skill(skill_entry["skill"])
                PersonaSkill.vincular(
                    persona_id=persona_id,
                    skill_id=skill_id,
                    nivel_aprendizado=skill_entry.get("nivel", 1),
                    como_obter_en=skill_entry.get("como_obter_en"),
                    como_obter_pt=skill_entry.get("como_obter_pt"),
                )

        # Cadastra os Equipamentos recomendados
        for equip in membro.get("equipamentos", []):
            Equipamento.criar(
                party_member_id=member_id,
                nome_en=equip["nome_en"],
                nome_pt=equip["nome_pt"],
                atributos=equip.get("atributos"),
                como_obter_en=equip.get("como_obter_en"),
                como_obter_pt=equip.get("como_obter_pt"),
            )


# A preencher com personagens e equipamentos.

DADOS_P3R = [
    {
        "nome": "Makoto Yuki",
        "tipo_arma": "Sword",
        "wild_card": True,
        "trait": {
            "nome_en": "Weakness Amp",
            "nome_pt": "Ampliar Fraqueza",
            "descricao_en": "Greatly increases damage when striking a foe's weakness.",
            "descricao_pt": "Aumenta muito o dano causado ao atingir a fraqueza de um inimigo.",
            "como_obter_en": "Complete 60% of the Velvet Room's Persona Compendium.",
            "como_obter_pt": "Complete 60% do Compêndio de Personas da Sala de Veludo.",
        },
        "personas": [],
        "equipamentos": [
            {
                "nota_en": "Magic Builds",
                "nota_pt": "Builds Mágicas",
                "item": {
                    "categoria": "weapon",
                    "nome_en": "Lucifer's Blade",
                    "nome_pt": "Lâmina de Lúcifer",
                    "atributos_en": "ATK 425 / HIT 95 / +Magic Ability + All Stats +7",
                    "atributos_pt": "ATK 425 / HIT 95 / +Habilidade Mágica + Todos os atributos +7",
                    "como_obter_en": "Mayoido Antiques (Lucifer)",
                    "como_obter_pt": "Antiquário Mayoido (Lúcifer)",
                },
            },
            {
                "nota_en": "Physical Builds",
                "nota_pt": "Builds Físicas",
                "item": {
                    "categoria": "weapon",
                    "nome_en": "Deus Xiphos",
                    "nome_pt": "Deus Xiphos",
                    "atributos_en": "ATK 360 / HIT 99 / +Ignore Resistances + Strength +7 (Physical Builds)",
                    "atributos_pt": "ATK 360 / HIT 99 / +Ignora Resistências + Força +7 (Builds Físicas)",
                    "como_obter_en": "Mayoido Antiques (Michael)",
                    "como_obter_pt": "Antiquário Mayoido (Miguel)",
                },
            },
            {
                "nota_en": None,
                "nota_pt": None,
                "item": {
                    "categoria": "armor",
                    "nome_en": "Armor of Light",
                    "nome_pt": "Armadura de Luz",
                    "atributos_en": "DEF 400 / High magic damage reduction",
                    "atributos_pt": "DEF 400 / Alta redução de dano mágico",
                    "como_obter_en": "Mayoido Antiques (Messiah)",
                    "como_obter_pt": "Antiquário Mayoido (Messias)",
                },
            },
            {
                "nota_en": None,
                "nota_pt": None,
                "item": {
                    "categoria": "shoes",
                    "nome_en": "Shoes of Light",
                    "nome_pt": "Sapatos de Luz",
                    "atributos_en": "EV 135 / Ali Dance",
                    "atributos_pt": "EV 135 / Dança de Ali",
                    "como_obter_en": "Mayoido Antiques (Messiah)",
                    "como_obter_pt": "Antiquário Mayoido (Messias)",
                },
            },
        ],
    },
    {
        "nome": "Yukari Takeba",
        "tipo_arma": "Bow",
        "wild_card": False,
        "trait": {
            "nome_en": "Healing Apex",
            "nome_pt": "Ápice Curativo",
            "descricao_en": "Reduces the SP cost of recovery skills to 25% of their normal SP cost.",
            "descricao_pt": "Reduz o custo de PE de habilidades de cura para 25% de seu custo de PE normal.",
            "como_obter_en": "Do 6 dorm activities with Yukari during nighttime (3 cooking and 3 watching DVD)",
            "como_obter_pt": "Realize 6 atividades de dormitório com Yukari durante a noite (3 cozinhando e 3 assistindo DVD).",
        },
        "personas": [
            {
                "nome_en": "Isis (Io)",
                "nome_pt": "Isis (Io)",
                "arcana_en": "Lovers",
                "arcana_pt": "Enamorados",
                "estagio": 1,
                "skills": [
                    {
                        "como_obter_en": "Learned at Level 38",
                        "como_obter_pt": "Aprendida no Nível 38",
                        "skill": {
                            "nome_en": "Garudyne",
                            "nome_pt": "Garudyne",
                            "descricao_en": "Deals heavy Wind damage to 1 foe.",
                            "descricao_pt": "Causa dano de Vento pesado a 1 inimigo.",
                            "custo_en": "12 SP",
                            "custo_pt": "12 PE",
                            "elemento_en": "Wind",
                            "elemento_pt": "Vento",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 66",
                        "como_obter_pt": "Aprendida no Nível 66",
                        "skill": {
                            "nome_en": "Magarudyne",
                            "nome_pt": "Magarudyne",
                            "descricao_en": "Deals heavy Wind damage to all foes.",
                            "descricao_pt": "Causa dano de Vento pesado a todos os inimigos.",
                            "custo_en": "24 SP",
                            "custo_pt": "24 PE",
                            "elemento_en": "Wind",
                            "elemento_pt": "Vento",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 70",
                        "como_obter_pt": "Aprendida no Nível 70",
                        "skill": {
                            "nome_en": "Mediarahan",
                            "nome_pt": "Mediarahan",
                            "descricao_en": "Fully restores party's HP.",
                            "descricao_pt": "Restaura completamente os PV da equipe.",
                            "custo_en": "40 SP",
                            "custo_pt": "40 PE",
                            "elemento_en": "Recovery",
                            "elemento_pt": "Recuperação",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 56",
                        "como_obter_pt": "Aprendida no Nível 56",
                        "skill": {
                            "nome_en": "Samarecarm",
                            "nome_pt": "Samarecarm",
                            "descricao_en": "Revives 1 fallen ally with full HP.",
                            "descricao_pt": "Revive 1 aliado caído com PV cheios.",
                            "custo_en": "35 SP",
                            "custo_pt": "35 PE",
                            "elemento_en": "Recovery",
                            "elemento_pt": "Recuperação",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 62",
                        "como_obter_pt": "Aprendida no Nível 62",
                        "skill": {
                            "nome_en": "Amrita Shower",
                            "nome_pt": "Chuva de Amrita",
                            "descricao_en": "Cures all ailments besides KO for all allies.",
                            "descricao_pt": "Cura aflições, exceto nocaute, para todos os aliados.",
                            "custo_en": "25 SP",
                            "custo_pt": "25 PE",
                            "elemento_en": "Recovery",
                            "elemento_pt": "Recuperação",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 59",
                        "como_obter_pt": "Aprendida no Nível 59",
                        "skill": {
                            "nome_en": "Masukunda",
                            "nome_pt": "Masukunda",
                            "descricao_en": "Decreases all foes' Accuracy/Evasion for 3 turns.",
                            "descricao_pt": "Diminui a Precisão/Evasão de todos os inimigos por 3 turnos.",
                            "custo_en": "24 SP",
                            "custo_pt": "24 PE",
                            "elemento_en": "Suporte",
                            "elemento_pt": "Suporte",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 30",
                        "como_obter_pt": "Aprendida no Nível 30",
                        "skill": {
                            "nome_en": "Wind Break",
                            "nome_pt": "Ruptura de Vento",
                            "descricao_en": "Negate Wind resistance of all foes for 3 turns.",
                            "descricao_pt": "Nega resistência a Vento de todos os inimigos por 3 turnos.",
                            "custo_en": "12 SP",
                            "custo_pt": "12 PE",
                            "elemento_en": "Suporte",
                            "elemento_pt": "Suporte",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 74",
                        "como_obter_pt": "Aprendida no Nível 74",
                        "skill": {
                            "nome_en": "Wind Amp",
                            "nome_pt": "Ampliar Vento",
                            "descricao_en": "Automatically strengthen Wind skills by 50%. Can stack.",
                            "descricao_pt": "Automaticamente fortalece habilidades de Vento em 50%. Acumula.",
                            "elemento_en": "Passive",
                            "elemento_pt": "Passiva",
                        },
                    },
                ],
            },
        ],
        "equipamentos": [
            {
                "nota_en": None,
                "nota_pt": None,
                "item": {
                    "categoria": "weapon",
                    "nome_en": "Quintessence Bow",
                    "nome_pt": "Arco da Quintessência",
                    "atributos_en": "ATK 400 / HIT 98 / +Auto Concentrate",
                    "atributos_pt": "ATK 400 / HIT 98 / +Auto Concentração",
                    "como_obter_en": "Mayoido Antiques (Chi You)",
                    "como_obter_pt": "Antiquário Mayoido (Chi You)",
                },
            },
            {
                "nota_en": "Good against physical-oriented enemies.",
                "nota_pt": "Boa contra inimigos orientados fisicamente.",
                "item": {
                    "categoria": "armor",
                    "nome_en": "Eternal Plate",
                    "nome_pt": "Placa Eterna",
                    "atributos_en": "DEF 375 / +High physical damage reduction",
                    "atributos_pt": "DEF 375 / +Alta redução de dano físico",
                    "como_obter_en": "Mayoido Antiques (Susano-o)",
                    "como_obter_pt": "Mayoido Antiques (Susano-o)",
                },
            },
            {
                "nota_en": "Generally good, higher DEF available.",
                "nota_pt": "Bom no geral, maior DEF disponível.",
                "item": {
                    "categoria": "armor",
                    "nome_en": "Armor of Light",
                    "nome_pt": "Armadura de Luz",
                    "atributos_en": "DEF 400 / High magic damage reduction",
                    "atributos_pt": "DEF 400 / Alta redução de dano mágico",
                    "como_obter_en": "Mayoido Antiques (Messiah)",
                    "como_obter_pt": "Antiquário Mayoido (Messias)",
                },
            },
            {
                "nota_en": None,
                "nota_pt": None,
                "item": {
                    "categoria": "shoes",
                    "nome_en": "Shoes of Light",
                    "nome_pt": "Sapatos de Luz",
                    "atributos_en": "EV 135 / Ali Dance",
                    "atributos_pt": "EV 135 / Dança de Ali",
                    "como_obter_en": "Mayoido Antiques (Messiah)",
                    "como_obter_pt": "Antiquário Mayoido (Messias)",
                },
            },
        ],
    },
    {
        "nome": "Junpei Iori",
        "tipo_arma": "Greatsword",
        "wild_card": False,
        "trait": {
            "nome_en": "Critical Amp",
            "nome_pt": "Ampliar Crítico",
            "descricao_en": "Greatly raises critical rate and greatly increasses critical hit strength.",
            "descricao_pt": "Aumenta muito a chance de crítico e a força do acerto crítico.",
            "como_obter_en": "Do 6 dorm activities with Junpei during nighttime (3 gardening and 3 reading).",
            "como_obter_pt": "Faça 6 atividades de dormitório com Junpei durante a noite (3 de jardinagem e 3 lendo).",
        },
        "personas": [
            {
                "nome_en": "Trismegistus (Hermes)",
                "nome_pt": "Trismegisto (Hermes)",
                "arcana_en": "Magician",
                "arcana_pt": "Mago",
                "estagio": 1,
                "skills": [
                    {
                        "como_obter_en": "Learned at Level 71",
                        "como_obter_pt": "Aprendida no Nível 71",
                        "skill": {
                            "nome_en": "Brave Blade",
                            "nome_pt": "Lâmina Valente",
                            "descricao_en": "Deals severe Slash damage to 1 foe.",
                            "descricao_pt": "Causa dano Cortante severo a 1 alvo.",
                            "custo_en": "20% HP",
                            "custo_pt": "20% PV",
                            "elemento_en": "Slash",
                            "elemento_pt": "Cortante"
                        },
                    }
                ],
            }
        ],
    },
]

DADOS_P4G = [
    {
        "nome": "Chie Satonaka",
        "tipo_equipamento": "Greaves",
        "personas": [
            {
                "nome": "Tomoe",
                "arcana": "Chariot",
                "estagio": 1,
                "skills": [],
            },
            {
                "nome": "Suzuka Gongen",
                "arcana": "Chariot",
                "estagio": 2,
                "skills": [],
            },
            {
                "nome": "Haraedo-no-Okami",
                "arcana": "Chariot",
                "estagio": 3,
                "skills": [
                    {
                        "nivel": 75,
                        "como_obter_en": "Third Awakening (Winter Event)",
                        "como_obter_pt": "Terceiro Despertar (Evento de Inverno)",
                        "skill": {
                            "nome_en": "Dragon Hustle",
                            "nome_pt": "Agito do Dragão",
                            "descricao_en": "Increases party's Attack, Defense and Agility for 3 turns.",
                            "descricao_pt": "Aumenta Ataque, Defesa e Agilidade do grupo por 3 turnos.",
                            "custo": "150 SP",
                            "elemento": "Support",
                        },
                    },
                ],
            },
        ],
        "equipamentos": [
            {
                "nome_en": "Moses Sandals",
                "nome_pt": "Sandálias de Moisés",
                "atributos": "ATK 402 / HIT 95 / Critical Rate Up (High)",
                "como_obter_en": "Defeat The Reaper",
                "como_obter_pt": "Derrote O Ceifador (The Reaper)",
            }
        ],
    },
]

DADOS_P5R = [
    {
        "nome": "Ren Amamiya",
        "tipo_arma": "Knife",
        "wild_card": True,
        "trait": None,
        "personas": [],
        "equipamentos": [...],
    },
    {
        "nome": "Ryuji Sakamoto",
        "tipo_equipamento": "Bludgeon / Shotgun",
        "personas": [
            {
                "nome": "Captain Kidd",
                "arcana": "Chariot",
                "estagio": 1,
                "skills": [],
            },
            {
                "nome": "Seiten Taisei",
                "arcana": "Chariot",
                "estagio": 2,
                "skills": [],
            },
            {
                "nome": "William",
                "arcana": "Chariot",
                "estagio": 3,
                "skills": [
                    {
                        "nivel": 75,
                        "como_obter_en": "Third Awakening (Third Semester)",
                        "como_obter_pt": "Terceiro Despertar (Terceiro Semestre)",
                        "skill": {
                            "nome_en": "Fighting Spirit",
                            "nome_pt": "Espírito de Luta",
                            "descricao_en": "Next Physical attack deals more than double damage for all allies.",
                            "descricao_pt": "Próximo ataque físico causa mais que o dobro de dano para todos os aliados.",
                            "custo": "80 SP",
                            "elemento": "Support",
                        },
                    },
                ],
            },
        ],
        "equipamentos": [
            {
                "nome_en": "Imprisoned Mjolnir",
                "nome_pt": "Mjolnir Aprisionado",
                "atributos": "ATK 324 / ACC 90 / Elec Damage +25%",
                "como_obter_en": "Electric Chair: Thor (Fusion Alarm)",
                "como_obter_pt": "Cadeira Elétrica: Thor (Alarme de Fusão)",
            }
        ],
    },
]


def executar_seed() -> None:
    print("Recriando banco de dados...")
    resetar_banco()

    print("Populando Persona 3 Reload...")
    popular_jogo("p3r", "Persona 3 Reload", DADOS_P3R)

    print("Populando Persona 4 Golden...")
    popular_jogo("p4g", "Persona 4 Golden", DADOS_P4G)

    print("Populando Persona 5 Royal...")
    popular_jogo("p5r", "Persona 5 Royal", DADOS_P5R)

    print("Seed concluído com sucesso!")


if __name__ == "__main__":
    executar_seed()
