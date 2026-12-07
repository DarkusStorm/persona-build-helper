import os

from data.database import DB_PATH, Database, init_db
from models import (
    Equipamento,
    Game,
    PartyMember,
    Persona,
    PersonaSkill,
    Skill,
    Trait,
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
        custo_en=dados_skill.get("custo_en"),
        custo_pt=dados_skill.get("custo_pt"),
        elemento_en=dados_skill.get("elemento_en"),
        elemento_pt=dados_skill.get("elemento_pt"),
    )
    assert skill_id is not None
    return skill_id


def obter_ou_criar_equipamento(game_id: str, dados_equip: dict) -> int:
    """Evita duplicar equipamentos compartilhados no mesmo jogo."""
    existente = Equipamento.buscar_por_nome(game_id, dados_equip["nome_en"])
    if existente:
        return existente["id"]

    equip_id = Equipamento.criar(
        game_id=game_id,
        categoria_en=dados_equip["categoria_en"],
        categoria_pt=dados_equip["categoria_pt"],
        nome_en=dados_equip["nome_en"],
        nome_pt=dados_equip["nome_pt"],
        atributos_en=dados_equip.get("atributos_en"),
        atributos_pt=dados_equip.get("atributos_pt"),
        como_obter_en=dados_equip.get("como_obter_en"),
        como_obter_pt=dados_equip.get("como_obter_pt"),
    )
    assert equip_id is not None
    return equip_id


def obter_ou_criar_trait(game_id: str, dados_trait: dict | None) -> int | None:
    """Busca ou cria uma Trait/Characteristic no respectivo jogo."""
    if not dados_trait:
        return None

    with Database() as db:
        existente = db.buscar_um(
            "SELECT id FROM trait WHERE game_id = ? AND nome_en = ?",
            (game_id, dados_trait["nome_en"]),
        )
        if existente:
            return existente["id"]

    return Trait.criar(
        game_id=game_id,
        nome_en=dados_trait["nome_en"],
        nome_pt=dados_trait["nome_pt"],
        descricao_en=dados_trait.get("descricao_en"),
        descricao_pt=dados_trait.get("descricao_pt"),
        como_obter_en=dados_trait.get("como_obter_en"),
        como_obter_pt=dados_trait.get("como_obter_pt"),
    )


def popular_jogo(game_id: str, titulo: str, elenco: list[dict]) -> None:
    """Insere um jogo e toda a cadeia de membros, traits, personas, skills e equipamentos."""
    Game.criar(game_id, titulo)

    for membro in elenco:
        membro_trait_id = obter_ou_criar_trait(game_id, membro.get("trait"))

        member_id = PartyMember.criar(
            game_id=game_id,
            nome=membro["nome"],
            tipo_arma_en=membro["tipo_arma_en"],
            tipo_arma_pt=membro["tipo_arma_pt"],
            wild_card=membro.get("wild_card", False),
            trait_id=membro_trait_id,
        )
        assert member_id is not None

        # Cadastra as Personas e suas respectivas Skills
        for persona_data in membro.get("personas", []):
            persona_trait_id = obter_ou_criar_trait(game_id, persona_data.get("trait"))

            persona_id = Persona.criar(
                party_member_id=member_id,
                nome=persona_data.get("nome") or persona_data["nome_en"],
                arcana_en=persona_data.get("arcana_en"),
                arcana_pt=persona_data.get("arcana_pt"),
                estagio=persona_data.get("estagio", 1),
                trait_id=persona_trait_id,
            )
            assert persona_id is not None

            for skill_entry in persona_data.get("skills", []):
                skill_id = obter_ou_criar_skill(skill_entry["skill"])
                PersonaSkill.vincular(
                    persona_id=persona_id,
                    skill_id=skill_id,
                    como_obter_en=skill_entry.get("como_obter_en"),
                    como_obter_pt=skill_entry.get("como_obter_pt"),
                )

        # Cadastra e vincula os Equipamentos recomendados
        for equip_entry in membro.get("equipamentos", []):
            equip_id = obter_ou_criar_equipamento(game_id, equip_entry["item"])
            Equipamento.vincular_membro(
                party_member_id=member_id,
                equipamento_id=equip_id,
                nota_en=equip_entry.get("nota_en"),
                nota_pt=equip_entry.get("nota_pt"),
            )


DADOS_P3R = [
    {
        "nome": "Makoto Yuki",
        "tipo_arma_en": "Sword",
        "tipo_arma_pt": "Espada",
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
                    "categoria_en": "weapon",
                    "categoria_pt": "arma",
                    "nome_en": "Lucifer's Blade",
                    "nome_pt": "Lâmina de Lúcifer",
                    "atributos_en": "ATK 425 / HIT 95 / All stats +7/+Magic Ability",
                    "atributos_pt": "ATK 425 / HIT 95 / +Habilidade Mágica + Todos os atributos +7",
                    "como_obter_en": "Mayoido Antiques (Lucifer)",
                    "como_obter_pt": "Antiquário Mayoido (Lúcifer)",
                },
            },
            {
                "nota_en": "Physical Builds",
                "nota_pt": "Builds Físicas",
                "item": {
                    "categoria_en": "weapon",
                    "categoria_pt": "arma",
                    "nome_en": "Deus Xiphos",
                    "nome_pt": "Deus Xiphos",
                    "atributos_en": "ATK 360 / HIT 99 / Strength+7/+Ignore enemy resistances",
                    "atributos_pt": "ATK 360 / HIT 99 / +Ignora Resistências + Força +7",
                    "como_obter_en": "Mayoido Antiques (Michael)",
                    "como_obter_pt": "Antiquário Mayoido (Miguel)",
                },
            },
            {
                "nota_en": None,
                "nota_pt": None,
                "item": {
                    "categoria_en": "armor",
                    "categoria_pt": "armadura",
                    "nome_en": "Armor of Light",
                    "nome_pt": "Armadura de Luz",
                    "atributos_en": "DEF 400 / +Reduce magic dmg (high)",
                    "atributos_pt": "DEF 400 / +Reduz dano mágico(G)",
                    "como_obter_en": "Mayoido Antiques (Messiah)",
                    "como_obter_pt": "Antiquário Mayoido (Messias)",
                },
            },
            {
                "nota_en": None,
                "nota_pt": None,
                "item": {
                    "categoria_en": "shoes",
                    "categoria_pt": "sapatos",
                    "nome_en": "Shoes of Light",
                    "nome_pt": "Sapatos de Luz",
                    "atributos_en": "EV 135 / +Ali Dance",
                    "atributos_pt": "EV 135 / Dança de Ali",
                    "como_obter_en": "Mayoido Antiques (Messiah)",
                    "como_obter_pt": "Antiquário Mayoido (Messias)",
                },
            },
        ],
    },
    {
        "nome": "Yukari Takeba",
        "tipo_arma_en": "Bow",
        "tipo_arma_pt": "Arco",
        "wild_card": False,
        "trait": {
            "nome_en": "Healing Apex",
            "nome_pt": "Ápice Curativo",
            "descricao_en": "Reduces the SP cost of recovery skills to 25% of their normal SP cost.",
            "descricao_pt": "Reduz o custo de PE de habilidades de cura para 25% de seu custo de PE normal.",
            "como_obter_en": "Do 6 dorm activities with Yukari during nighttime (3 by cooking and 3 by watching DVD).",
            "como_obter_pt": "Realize 6 atividades de dormitório com Yukari durante a noite (3 ao cozinhar e 3 ao assistir DVD).",
        },
        "personas": [
            {
                "nome": "Io / Isis",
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
                            "descricao_pt": "Restaura completamente os PV do grupo.",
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
                            "descricao_pt": "Revive 1 aliado caído com todos os PV.",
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
                            "descricao_pt": "Cura todas as aflições do grupo todo, exceto Nocaute.",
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
                            "descricao_pt": "Diminui Precisão/Evasão de todos os inimigos por 3 turnos.",
                            "custo_en": "24 SP",
                            "custo_pt": "24 PE",
                            "elemento_en": "Support",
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
                            "elemento_en": "Support",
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
                            "descricao_pt": "Fortalece habilidades de Vento automaticamente em 50%. Acumula.",
                            "custo_en": None,
                            "custo_pt": None,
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
                    "categoria_en": "weapon",
                    "categoria_pt": "arma",
                    "nome_en": "Quintessence Bow",
                    "nome_pt": "Arco Quintessencial",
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
                    "categoria_en": "armor",
                    "categoria_pt": "armadura",
                    "nome_en": "Eternal Plate",
                    "nome_pt": "Placa Eterna",
                    "atributos_en": "DEF 375 / +Reduce phys dmg (high)",
                    "atributos_pt": "DEF 375 / +Alta redução de dano físico",
                    "como_obter_en": "Mayoido Antiques (Susano-o)",
                    "como_obter_pt": "Antiquário Mayoido (Susano-o)",
                },
            },
            {
                "nota_en": "Generally good, highest DEF available.",
                "nota_pt": "Bom no geral, maior DEF disponível.",
                "item": {
                    "categoria_en": "armor",
                    "categoria_pt": "armadura",
                    "nome_en": "Armor of Light",
                    "nome_pt": "Armadura da Luz",
                    "atributos_en": "DEF 400 / +High magic damage reduction",
                    "atributos_pt": "DEF 400 / +Reduz dano mágico(G)",
                    "como_obter_en": "Mayoido Antiques (Messiah)",
                    "como_obter_pt": "Antiquário Mayoido (Messias)",
                },
            },
            {
                "nota_en": None,
                "nota_pt": None,
                "item": {
                    "categoria_en": "shoes",
                    "categoria_pt": "sapatos",
                    "nome_en": "Shoes of Light",
                    "nome_pt": "Sapatos de Luz",
                    "atributos_en": "EV 135 / +Ali Dance",
                    "atributos_pt": "EV 135 / +Dança de Ali",
                    "como_obter_en": "Mayoido Antiques (Messiah)",
                    "como_obter_pt": "Antiquário Mayoido (Messias)",
                },
            },
        ],
    },
    {
        "nome": "Junpei Iori",
        "tipo_arma_en": "Greatsword",
        "tipo_arma_pt": "Espadão",
        "wild_card": False,
        "trait": {
            "nome_en": "Critical Amp",
            "nome_pt": "Ampliar Crítico",
            "descricao_en": "Greatly raises critical rate and greatly increases critical hit strength.",
            "descricao_pt": "Aumenta muito a chance de crítico e a força do acerto crítico.",
            "como_obter_en": "Do 6 dorm activities with Junpei during nighttime (3 gardening and 3 reading).",
            "como_obter_pt": "Faça 6 atividades de dormitório com Junpei durante a noite (3 de jardinagem e 3 lendo).",
        },
        "personas": [
            {
                "nome": "Hermes / Trismegistus",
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
                            "elemento_pt": "Cortante",
                        },
                    },
                    {
                        "como_obter_en": "",
                        "como_obter_pt": "",
                        "skill": {
                            "nome_en": "Power Slash",
                            "nome_pt": ""
                        }
                    }
                    
                ],
            }
        ],
        "equipamentos": [
        ],
    },
]

DADOS_P4G = [
    {
        "nome": "Chie Satonaka",
        "tipo_arma_en": "Greaves",
        "tipo_arma_pt": "Grevas",
        "wild_card": False,
        "trait": None,
        "personas": [
            {
                "nome": "Tomoe / Suzuka Gongen / Haraedo-no-Okami",
                "arcana_en": "Chariot",
                "arcana_pt": "Carruagem",
                "estagio": 1,
                "skills": [
                    {
                        "como_obter_en": "Third Awakening (Winter Event)",
                        "como_obter_pt": "Terceiro Despertar (Evento de Inverno)",
                        "skill": {
                            "nome_en": "Dragon Hustle",
                            "nome_pt": "Agito do Dragão",
                            "descricao_en": "Increases party's Attack, Defense and Agility for 3 turns.",
                            "descricao_pt": "Aumenta Ataque, Defesa e Agilidade do grupo por 3 turnos.",
                            "custo_en": "150 SP",
                            "custo_pt": "150 PE",
                            "elemento_en": "Support",
                            "elemento_pt": "Suporte",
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
                    "categoria_en": "weapon",
                    "categoria_pt": "arma",
                    "nome_en": "Moses Sandals",
                    "nome_pt": "Sandálias de Moisés",
                    "atributos_en": "ATK 402 / HIT 95 / Critical Rate Up (High)",
                    "atributos_pt": "ATK 402 / HIT 95 / Taxa de Crítico Aumentada (Alta)",
                    "como_obter_en": "Defeat The Reaper",
                    "como_obter_pt": "Derrote O Ceifador (The Reaper)",
                },
            }
        ],
    },
]

DADOS_P5R = [
    {
        "nome": "Ren Amamiya",
        "tipo_arma_en": "Knife",
        "tipo_arma_pt": "Faca",
        "wild_card": True,
        "trait": None,
        "personas": [],
        "equipamentos": [],
    },
    {
        "nome": "Ryuji Sakamoto",
        "tipo_arma_en": "Bludgeon",
        "tipo_arma_pt": "Clava",
        "wild_card": False,
        "trait": None,
        "personas": [
            {
                "nome": "William (Captain Kidd)",
                "arcana_en": "Chariot",
                "arcana_pt": "Carruagem",
                "estagio": 1,
                "trait": {
                    "nome_en": "Raging Temper",
                    "nome_pt": "Temperamento Furioso",
                    "descricao_en": "Increases Physical attack damage by 40% for all allies.",
                    "descricao_pt": "Aumenta o dano de ataques físicos em 40% para todos os aliados.",
                },
                "skills": [
                    {
                        "como_obter_en": "Third Awakening (Third Semester)",
                        "como_obter_pt": "Terceiro Despertar (Terceiro Semestre)",
                        "skill": {
                            "nome_en": "Fighting Spirit",
                            "nome_pt": "Espírito de Luta",
                            "descricao_en": "Next Physical attack deals more than double damage for all allies.",
                            "descricao_pt": "Próximo ataque físico causa mais que o dobro de dano para todos os aliados.",
                            "custo_en": "80 SP",
                            "custo_pt": "80 PE",
                            "elemento_en": "Support",
                            "elemento_pt": "Suporte",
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
                    "categoria_en": "weapon",
                    "categoria_pt": "arma",
                    "nome_en": "Imprisoned Mjolnir",
                    "nome_pt": "Mjolnir Aprisionado",
                    "atributos_en": "ATK 324 / ACC 90 / Elec Damage +25%",
                    "atributos_pt": "ATK 324 / ACC 90 / Dano Elétrico +25%",
                    "como_obter_en": "Electric Chair: Thor (Fusion Alarm)",
                    "como_obter_pt": "Cadeira Elétrica: Thor (Alarme de Fusão)",
                },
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