import os

from models import (
    Equipamento,
    Game,
    PartyMember,
    Persona,
    PersonaSkill,
    Skill,
    Trait,
)
from models.database import DB_PATH, Database, init_db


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
                nome_en=persona_data.get("nome_en"),
                nome_pt=persona_data.get("nome_pt"),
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
                "nota_en": "Magic Builds.",
                "nota_pt": "Builds Mágicas.",
                "item": {
                    "categoria_en": "weapon",
                    "categoria_pt": "arma",
                    "nome_en": "Lucifer's Blade",
                    "nome_pt": "Lâmina de Lúcifer",
                    "atributos_en": "ATK 425 / HIT 95 / All stats +7/+Magic Ability",
                    "atributos_pt": "ATK 425 / HIT 95 / Todos os atributos +7/+Habilidade Mágica",
                    "como_obter_en": "Mayoido Antiques: Dead Moon's Husk + Fallen Angel's Wing (Lucifer) + 10 Gold Quartz & 10 Ruby.",
                    "como_obter_pt": "Antiquário Mayoido: Carcaça de Lua Morta + Asa de Anjo Caído (Lúcifer) + 10 Quartzo Dourado & 10 Rubi.",
                },
            },
            {
                "nota_en": "Physical Builds.",
                "nota_pt": "Builds Físicas.",
                "item": {
                    "categoria_en": "weapon",
                    "categoria_pt": "arma",
                    "nome_en": "Deus Xiphos",
                    "nome_pt": "Deus Xiphos",
                    "atributos_en": "ATK 360 / HIT 99 / Strength+7/+Ignore enemy resistances",
                    "atributos_pt": "ATK 360 / HIT 99 / Força +7/+Ignora resistências ",
                    "como_obter_en": "Mayoido Antiques: Nihil Black Model + Archangel Wings (Michael) + 5 Gold Quartz & 3 Ruby.",
                    "como_obter_pt": "Antiquário Mayoido: Modelo Preto Nihil + Asas de Arcanjo (Miguel) + 5 Quartzo Dourado & 3 Rubi.",
                },
            },
            {
                "nota_en": None,
                "nota_pt": None,
                "item": {
                    "categoria_en": "armor",
                    "categoria_pt": "armadura",
                    "nome_en": "Armor of Light",
                    "nome_pt": "Armadura da Luz",
                    "atributos_en": "DEF 400 / +Reduce magic dmg (high)",
                    "atributos_pt": "DEF 400 / +Reduz dano mágico (G)",
                    "como_obter_en": "Mayoido Antiques: Dead Moon's Husk + Savior's Augite (Messiah) + 10 Diamond & 5 Ruby.",
                    "como_obter_pt": "Antiquário Mayoido: Carcaça de Lua Morta + Augita do Salvador (Messias) + 10 Diamante & 5 Rubi.",
                },
            },
            {
                "nota_en": None,
                "nota_pt": None,
                "item": {
                    "categoria_en": "shoes",
                    "categoria_pt": "sapatos",
                    "nome_en": "Shoes of Light",
                    "nome_pt": "Sapato da Luz",
                    "atributos_en": "EV 135 / +Ali Dance",
                    "atributos_pt": "EV 135 / +Dança de Ali",
                    "como_obter_en": "Mayoido Antiques: Dead Moon's Husk + Savior's Augite (Messiah) + 10 Diamond & 5 Ruby.",
                    "como_obter_pt": "Antiquário Mayoido: Carcaça de Lua Morta + Augita do Salvador (Messias) + 10 Diamante & 5 Rubi.",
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
            "descricao_pt": "Habilidades de recuperação custam apenas 25% dos PE.",
            "como_obter_en": "Do 6 dorm activities with Yukari during nighttime (3 cooking and 3 watching DVD).",
            "como_obter_pt": "Realize 6 atividades de dormitório com Yukari durante a noite (3 cozinhando e 3 assistindo DVD).",
        },
        "personas": [
            {
                "nome_en": "Io / Isis",
                "nome_pt": "Io / Ísis",
                "arcana_en": "Lovers",
                "arcana_pt": "Enamorados",
                "estagio": 1,
                "skills": [
                    {
                        "como_obter_en": "Learned at Level 50",
                        "como_obter_pt": "Aprendida no Nível 50",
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
                            "descricao_en": "Decreases all foes' Accuracy/Evasion (-40%) for 3 turns.",
                            "descricao_pt": "Diminui Precisão/Evasão de todos os inimigos (-40%) por 3 turnos.",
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
                            "descricao_pt": "Nega a resistência a Vento de todos os inimigos por 3 turnos.",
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
            }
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
                    "como_obter_en": "Mayoido Antiques: Nihil Black Model + Bull Warrior Horns (Chi You) + 5 Gold Quartz & 3 Ruby.",
                    "como_obter_pt": "Antiquário Mayoido: Modelo Preto Nihil + Chifres do Touro Bélico (Chi You) + 5 Quartzo Dourado & 3 Rubi.",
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
                    "atributos_pt": "DEF 375 / +Reduz dano físico (G)",
                    "como_obter_en": "Mayoido Antiques: Nihil Black Model + Susano-o's Cloth (Susano-o) + 10 Garnet & 5 Opal.",
                    "como_obter_pt": "Antiquário Mayoido: Modelo Preto Nihil + Tecido de Susano-o (Susano-o) + 10 Granda & 5 Opala.",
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
                    "atributos_en": "DEF 400 / +Reduce magic dmg (high)",
                    "atributos_pt": "DEF 400 / +Reduz dano mágico (G)",
                    "como_obter_en": "Mayoido Antiques: Dead Moon's Husk + Savior's Augite (Messiah) + 10 Diamond & 5 Ruby.",
                    "como_obter_pt": "Antiquário Mayoido: Carcaça de Lua Morta + Augita do Salvador (Messias) + 10 Diamante & 5 Rubi.",
                },
            },
            {
                "nota_en": None,
                "nota_pt": None,
                "item": {
                    "categoria_en": "shoes",
                    "categoria_pt": "sapatos",
                    "nome_en": "Shoes of Light",
                    "nome_pt": "Sapato da Luz",
                    "atributos_en": "EV 135 / +Ali Dance",
                    "atributos_pt": "EV 135 / +Dança de Ali",
                    "como_obter_en": "Mayoido Antiques: Dead Moon's Husk + Savior's Augite (Messiah) + 10 Diamond & 5 Ruby.",
                    "como_obter_pt": "Mayoido Antiques: Dead Moon's Husk + Savior's Augite (Messiah) + 10 Diamond & 5 Ruby.",
                },
            },
            {
                "nota_en": None,
                "nota_pt": None,
                "item": {
                    "categoria_en": "acessory",
                    "categoria_pt": "acessório",
                    "nome_en": "Lightning Gloves",
                    "nome_pt": "Luvas de Raio",
                    "atributos_en": "+Null Elec",
                    "atributos_pt": "+Anular Raio",
                    "como_obter_en": "Mayoido Antiques: Nihil White Model + Thunder Whetstone (Thor) + 5 Opal & 2 Ruby.",
                    "como_obter_pt": "Antiquário Mayoido: Modelo Branco Nihil + Amolador do Trovão (Thor) + 5 Opala & 2 Rubi.",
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
            "descricao_en": "Greatly raises critical rate (+10%) and greatly increases critical hit strength (+40%).",
            "descricao_pt": "Aumenta muito a taxa de crítico (+10%) e a força do acerto crítico (+40%).",
            "como_obter_en": "Do 6 dorm activities with Junpei during nighttime (3 gardening and 3 reading).",
            "como_obter_pt": "Faça 6 atividades de dormitório com Junpei durante a noite (3 de jardinagem e 3 lendo).",
        },
        "personas": [
            {
                "nome_en": "Hermes / Trismegistus",
                "nome_pt": "Hermes / Trismegisto",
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
                        "como_obter_en": "Learned at Level 75",
                        "como_obter_pt": "Aprendida no Nível 75",
                        "skill": {
                            "nome_en": "Vorpal Blade",
                            "nome_pt": "Lâmina Vorpal",
                            "descricao_en": "Deals severe Slash damage to all foes.",
                            "descricao_pt": "Causa dano Cortante severo a todos os inimigos.",
                            "custo_en": "22% HP",
                            "custo_pt": "22% PV",
                            "elemento_en": "Slash",
                            "elemento_pt": "Cortante",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 60",
                        "como_obter_pt": "Aprendida no Nível 60",
                        "skill": {
                            "nome_en": "Vile Assault",
                            "nome_pt": "Assalto Perverso",
                            "descricao_en": "Deals heavy Pierce damage to 1 foe. More damage (+50%) to downed foe.",
                            "descricao_pt": "Causa dano Perfurante pesado a 1 inimigo. Causa mais dano (+50%) a inimigos caídos.",
                            "custo_en": "15% HP",
                            "custo_pt": "15% PV",
                            "elemento_en": "Pierce",
                            "elemento_pt": "Perfurante",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 64",
                        "como_obter_pt": "Aprendida no Nível 64",
                        "skill": {
                            "nome_en": "Agidyne",
                            "nome_pt": "Agidyne",
                            "descricao_en": "Deals heavy Fire damage to 1 foe.",
                            "descricao_pt": "Causa dano de Fogo pesado a 1 inimigo.",
                            "custo_en": "12 SP",
                            "custo_pt": "12 PE",
                            "elemento_en": "Fire",
                            "elemento_pt": "Fogo",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 51",
                        "como_obter_pt": "Aprendida no Nível 51",
                        "skill": {
                            "nome_en": "Marakukaja",
                            "nome_pt": "Marakukaja",
                            "descricao_en": "Increases party's Defense (+40%) for 3 turns.",
                            "descricao_pt": "Aumenta a Defesa do grupo (+40%) por 3 turnos.",
                            "custo_en": "24 SP",
                            "custo_pt": "24 PE",
                            "elemento_en": "Support",
                            "elemento_pt": "Suporte",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 57",
                        "como_obter_pt": "Aprendida no Nível 57",
                        "skill": {
                            "nome_en": "High Counter",
                            "nome_pt": "Represália",
                            "descricao_en": "20% chance of reflecting physical skills. Does not stack.",
                            "descricao_pt": "20% de chance de refletir habilidades físicas. Não acumula.",
                            "custo_en": None,
                            "custo_pt": None,
                            "elemento_en": "Passive",
                            "elemento_pt": "Passiva",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 44",
                        "como_obter_pt": "Aprendida no Nível 44",
                        "skill": {
                            "nome_en": "Shift Boost",
                            "nome_pt": "Reforçar Troca",
                            "descricao_en": "Attack up by 10% until the end of turn when on the receiving end of a Shift.",
                            "descricao_pt": "Aumenta Ataque em 10% até o fim do turno após receber uma Troca.",
                            "custo_en": None,
                            "custo_pt": None,
                            "elemento_en": "Passive",
                            "elemento_pt": "Passiva",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 67",
                        "como_obter_pt": "Aprendida no Nível 67",
                        "skill": {
                            "nome_en": "Regenerate 3",
                            "nome_pt": "Regeneração 3",
                            "descricao_en": "Automatically recover 6% of max HP each turn in battle.",
                            "descricao_pt": "Automaticamente recupera 6% dos PV máximos a cada turno em batalha.",
                            "custo_en": None,
                            "custo_pt": None,
                            "elemento_en": "Passive",
                            "elemento_pt": "Passiva",
                        },
                    },
                ],
            }
        ],
        "equipamentos": [
            {
                "nota_en": None,
                "nota_pt": None,
                "item": {
                    "categoria_en": "weapon",
                    "categoria_pt": "arma",
                    "nome_en": "Masakado's Katana",
                    "nome_pt": "Katana de Masakado",
                    "atributos_en": "ATK 440 / HIT 92 / All stats+5/+Apt Pupil",
                    "atributos_pt": "ATK 440 / HIT 92 / Todos os atributos+5/+Aprendiz Hábil",
                    "como_obter_en": "Mayoido Antiques: Dead Moon's Husk + Emperor's Sake Cup (Masakado) + 5 Ruby & 5 Gold Quartz.",
                    "como_obter_pt": "Antiquário Mayoido: Carcaça de Lua Morta + Copo do Imperador (Masakado) + 5 Rubi & 5 Quartzo Dourado.",
                },
            },
            {
                "nota_en": None,
                "nota_pt": None,
                "item": {
                    "categoria_en": "armor",
                    "categoria_pt": "armadura",
                    "nome_en": "Armor of Light",
                    "nome_pt": "Armadura da Luz",
                    "atributos_en": "DEF 400 / +Reduce magic dmg (high)",
                    "atributos_pt": "DEF 400 / +Reduz dano mágico (G)",
                    "como_obter_en": "Mayoido Antiques: Dead Moon's Husk + Savior's Augite (Messiah) + 10 Diamond & 5 Ruby.",
                    "como_obter_pt": "Mayoido Antiques: Dead Moon's Husk + Savior's Augite (Messiah) + 10 Diamond & 5 Ruby.",
                },
            },
            {
                "nota_en": "Damage-oriented, as THE MAN is!",
                "nota_pt": "Orientado para dano, como O CARA é!",
                "item": {
                    "categoria_en": "shoes",
                    "categoria_pt": "sapatos",
                    "nome_en": "Dragon Boots",
                    "nome_pt": "Bota de Dragão",
                    "atributos_en": "EV 108 / +Auto Tarukabellion (Auto Tarukaja + Auto Rebellion)",
                    "atributos_pt": "EV 108 / +Auto Insurreição (Auto Tarukaja + Auto Rebelião)",
                    "como_obter_en": "Mayoido Antiques: Prime Nihil Cloth + 3 Emerald & 1 Gold Quartz.",
                    "como_obter_pt": "Antiquário Mayoido: Tecido Nihil Superior + 3 Esmeralda & 1 Quartzo Dourado.",
                },
            },
            {
                "nota_en": None,
                "nota_pt": None,
                "item": {
                    "categoria_en": "acessory",
                    "categoria_pt": "acessório",
                    "nome_en": "Nandaka Bracers",
                    "nome_pt": "Braçais de Nandaka",
                    "atributos_en": "+Slash Amp",
                    "atributos_pt": "+Ampliar Corte",
                    "como_obter_en": "Mayoido Antiques: Prime Nihil Ore + 2 Gold Quartz & 5 Opal.",
                    "como_obter_pt": "Antiquário Mayoido: Minério Nihil Superior + 2 Quartzo Dourado & 5 Opala.",
                },
            },
        ],
    },
    {
        "nome": "Akihiko Sanada",
        "tipo_arma_en": "Gloves",
        "tipo_arma_pt": "Luvas",
        "wild_card": False,
        "trait": {
            "nome_en": "Buff Amp",
            "nome_pt": "Ampliar Bônus",
            "descricao_en": "Greatly increases (+30%) the effects of buffs on self.",
            "descricao_pt": "Aumenta muito (+30%) os efeitos dos próprios acréscimos.",
            "como_obter_en": "Do 6 dorm activities with Akihiko during nighttime (3 cooking and 3 watching DVD).",
            "como_obter_pt": "Realize 6 atividades de dormitório com Akihiko durante a noite (3 cozinhando e 3 assistindo DVD).",
        },
        "personas": [
            {
                "nome_en": "Polydeuces / Caesar",
                "nome_pt": "Polideuces / César",
                "arcana_en": "Emperor",
                "arcana_pt": "Imperador",
                "estagio": 1,
                "skills": [
                    {
                        "como_obter_en": "Learned at Level 72",
                        "como_obter_pt": "Aprendida no Nível 72",
                        "skill": {
                            "nome_en": "God's Hand",
                            "nome_pt": "Mão Divina",
                            "descricao_en": "Deals massive Strike damage to 1 foe.",
                            "descricao_pt": "Causa dano Contundente massivo a 1 inimigo.",
                            "custo_en": "25% HP",
                            "custo_pt": "25% PV",
                            "elemento_en": "Strike",
                            "elemento_pt": "Contundente",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 54",
                        "como_obter_pt": "Aprendida no Nível 54",
                        "skill": {
                            "nome_en": "Ziodyne",
                            "nome_pt": "Ziodyne",
                            "descricao_en": "Deals heavy Elec damage to 1 foe. Low chance (15%) of inflicting Shock.",
                            "descricao_pt": "Causa dano de Raio pesado a 1 inimigo. Baixa chance (15%) de infligir Choque.",
                            "custo_en": "14 SP",
                            "custo_pt": "14 PE",
                            "elemento_en": "Elec",
                            "elemento_pt": "Raio",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 67",
                        "como_obter_pt": "Aprendida no Nível 67",
                        "skill": {
                            "nome_en": "Maziodyne",
                            "nome_pt": "Maziodyne",
                            "descricao_en": "Deals heavy Elec damage to all foes. Low chance (+10%) of inflicting Shock.",
                            "descricao_pt": "Causa dano de Raio pesado a todos os inimigos. Baixa chance (+10%) de infligir Choque.",
                            "custo_en": "24 SP",
                            "custo_pt": "24 PE",
                            "elemento_en": "Elec",
                            "elemento_pt": "Raio",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 50",
                        "como_obter_pt": "Aprendida no Nível 50",
                        "skill": {
                            "nome_en": "Masukukaja",
                            "nome_pt": "Masukukaja",
                            "descricao_en": "Increases party's Accuracy/Evasion for 3 turns.",
                            "descricao_pt": "Aumenta Precisão/Evasão do grupo por 3 turnos.",
                            "custo_en": "24 SP",
                            "custo_pt": "24 PE",
                            "elemento_en": "Support",
                            "elemento_pt": "Suporte",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 46",
                        "como_obter_pt": "Aprendida no Nível 46",
                        "skill": {
                            "nome_en": "Matarunda",
                            "nome_pt": "Matarunda",
                            "descricao_en": "Decreases all foes' Attack (-40%) for 3 turns.",
                            "descricao_pt": "Diminui o Ataque de todos os inimigos (-40%) por 3 turnos.",
                            "custo_en": "24 SP",
                            "custo_pt": "24 PE",
                            "elemento_en": "Support",
                            "elemento_pt": "Suporte",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 32",
                        "como_obter_pt": "Aprendida no Nível 32",
                        "skill": {
                            "nome_en": "Elec Boost",
                            "nome_pt": "Reforçar Raio",
                            "descricao_en": "Automatically strengthen Electric skills by 25%.",
                            "descricao_pt": "Fortalece habilidades de Raio automaticamente em 25%.",
                            "custo_en": None,
                            "custo_pt": None,
                            "elemento_en": "Passive",
                            "elemento_pt": "Passiva",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 75",
                        "como_obter_pt": "Aprendida no Nível 75",
                        "skill": {
                            "nome_en": "Elec Amp",
                            "nome_pt": "Ampliar Raio",
                            "descricao_en": "Automatically strengthen Electric skills by 50%. Can stack.",
                            "descricao_pt": "Fortalece habilidades de Raio automaticamente em 50%. Acumula.",
                            "custo_en": None,
                            "custo_pt": None,
                            "elemento_en": "Passive",
                            "elemento_pt": "Passiva",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 62",
                        "como_obter_pt": "Aprendida no Nível 62",
                        "skill": {
                            "nome_en": "Evade Ice",
                            "nome_pt": "Evadir Gelo",
                            "descricao_en": "Greatly increase Evasion against Ice skills. Does not stack.",
                            "descricao_pt": "Aumenta muito Evasão contra habilidades de Gelo. Não acumula.",
                            "custo_en": None,
                            "custo_pt": None,
                            "elemento_en": "Passive",
                            "elemento_pt": "Passiva",
                        },
                    },
                ],
            }
        ],
        "equipamentos": [
            {
                "nota_en": "Having Auto-makajas buffs on one of the protagonist's Personas makes Double Ziggurat better than Evil Gloves for damage.",
                "nota_pt": "Ter bônus de Auto-makaja em um dos Personas do protagonista torna Zigurat Duplo melhor do que Luvas Malignas para dano.",
                "item": {
                    "categoria_en": "weapon",
                    "categoria_pt": "arma",
                    "nome_en": "Double Ziggurat",
                    "nome_pt": "Zigurat Duplo",
                    "atributos_en": "ATK 300 / HIT 97 / +Strike Amp",
                    "atributos_pt": "ATK 300 / HIT 97 / +Ampliar Contusão",
                    "como_obter_en": "Mayoido Antiques: Prime Nihil Blade + 3 Opal & 3 Silver Quartz.",
                    "como_obter_pt": "Antiquário Mayoido: Lâmina Nihil Superior + 3 Opala & 3 Quartzo Prateado.",
                },
            },
            {
                "nota_en": None,
                "nota_pt": None,
                "item": {
                    "categoria_en": "armor",
                    "categoria_pt": "armadura",
                    "nome_en": "Armor of Light",
                    "nome_pt": "Armadura da Luz",
                    "atributos_en": "DEF 400 / +Reduce magic dmg (high)",
                    "atributos_pt": "DEF 400 / +Reduz dano mágico (G)",
                    "como_obter_en": "Mayoido Antiques: Dead Moon's Husk + Savior's Augite (Messiah) + 10 Diamond & 5 Ruby.",
                    "como_obter_pt": "Antiquário Mayoido: Carcaça de Lua Morta + Asa de Anjo Caído (Lúcifer) + 10 Quartzo Dourado & 10 Rubi.",
                },
            },
            {
                "nota_en": None,
                "nota_pt": None,
                "item": {
                    "categoria_en": "shoes",
                    "categoria_pt": "sapatos",
                    "nome_en": "Shoes of Light",
                    "nome_pt": "Sapato da Luz",
                    "atributos_en": "EV 135 / +Ali Dance",
                    "atributos_pt": "EV 135 / +Dança de Ali",
                    "como_obter_en": "Mayoido Antiques: Dead Moon's Husk + Savior's Augite (Messiah) + 10 Diamond & 5 Ruby.",
                    "como_obter_pt": "Antiquário Mayoido: Carcaça de Lua Morta + Asa de Anjo Caído (Lúcifer) + 10 Quartzo Dourado & 10 Rubi.",
                },
            },
            {
                "nota_en": "Having Evade Ice makes it more valuable to use Strike Bracers rather than Frozen Stone in most situations.",
                "nota_pt": "Possuir Evadir Gelo torna mais valioso usar Braçais de Contusão ao invés de Pedra Congelada na maioria das situações.",
                "item": {
                    "categoria_en": "accessory",
                    "categoria_pt": "acessório",
                    "nome_en": "Strike Bracers",
                    "nome_pt": "Braçais de Contusão",
                    "atributos_en": "+Strike Boost",
                    "atributos_pt": "+Reforçar Contusão",
                    "como_obter_en": "Mayoido Antiques: AS Generic Material + 5 Black Quartz.",
                    "como_obter_pt": "Antiquário Mayoido: Material Genérico AS + 5 Quartzo Negro.",
                },
            },
        ],
    },
    {
        "nome": "Mitsuru Kirijo",
        "tipo_arma_en": "Rapier",
        "tipo_arma_pt": "Rapieira",
        "wild_card": False,
        "trait": {
            "nome_en": "Ailment Surge",
            "nome_pt": "Surto de Aflição",
            "descricao_en": "Greatly increases critical rate (+15%) on foes with ailments (with Mitsuru in battle).",
            "descricao_pt": "Muito mais taxa de crít. (+15%) em inimigos com aflições (c/ Mitsuru presente).",
            "como_obter_en": "Do 6 dorm activities with Mitsuru during nighttime (3 brewing coffee and 3 reading).",
            "como_obter_pt": "Realize 6 atividades de dormitório com Mitsuru durante a noite (3 preparando café e 3 lendo).",
        },
        "personas": [
            {
                "nome_en": "Penthesilea / Artemisia",
                "nome_pt": "Pentesileia / Artemísia",
                "arcana_en": "Empress",
                "arcana_pt": "Imperatriz",
                "estagio": 1,
                "skills": [
                    {
                        "como_obter_en": "Learned at Level 73",
                        "como_obter_pt": "Aprendida no Nível 73",
                        "skill": {
                            "nome_en": "Diamond Dust",
                            "nome_pt": "Pó de Diamante",
                            "descricao_en": "Deals severe Ice damage to 1 foe. Medium chance (60%) of inflicting Freeze.",
                            "descricao_pt": "Causa dano de Gelo severo a 1 inimigo. Média chance (60%) de Congelamento.",
                            "custo_en": "46 SP",
                            "custo_pt": "46 PE",
                            "elemento_en": "Ice",
                            "elemento_pt": "Gelo",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 67",
                        "como_obter_pt": "Aprendida no Nível 67",
                        "skill": {
                            "nome_en": "Mabufudyne",
                            "nome_pt": "Mabufudyne",
                            "descricao_en": "Deals heavy Ice damage to all foes. Low chance (10%) of inflicting Freeze.",
                            "descricao_pt": "Causa dano de Gelo pesado a todos os inimigos. Baixa chance (10%) de Congelamento.",
                            "custo_en": "24 SP",
                            "custo_pt": "24 PE",
                            "elemento_en": "Ice",
                            "elemento_pt": "Gelo",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 44",
                        "como_obter_pt": "Aprendida no Nível 44",
                        "skill": {
                            "nome_en": "Neuro Slash",
                            "nome_pt": "Corte Neural",
                            "descricao_en": "Deals medium Slash damage to all foes. Low chance (50%) of Confuse.",
                            "descricao_pt": "Causa dano Cortante médio a todos os inimigos. Baixa chance (50%) de Confusão.",
                            "custo_en": "16% HP",
                            "custo_pt": "16% PV",
                            "elemento_en": "Slash",
                            "elemento_pt": "Cortante",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 55",
                        "como_obter_pt": "Aprendida no Nível 55",
                        "skill": {
                            "nome_en": "Concentrate",
                            "nome_pt": "Concentração",
                            "descricao_en": "Next magic attack will deal more than double the damage (+130%).",
                            "descricao_pt": "Mais que dobra o dano do próximo ataque mágico (+130%).",
                            "custo_en": "30 SP",
                            "custo_pt": "30 PE",
                            "elemento_en": "Support",
                            "elemento_pt": "Suporte",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 59",
                        "como_obter_pt": "Aprendida no Nível 59",
                        "skill": {
                            "nome_en": "Marakunda",
                            "nome_pt": "Marakunda",
                            "descricao_en": "Decreases all foes' Defense (-40%) for 3 turns.",
                            "descricao_pt": "Diminui a Defesa (-40%) de todos os inimigos por 3 turnos.",
                            "custo_en": "24 SP",
                            "custo_pt": "24 PE",
                            "elemento_en": "Support",
                            "elemento_pt": "Suporte",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 33",
                        "como_obter_pt": "Aprendida no Nível 33",
                        "skill": {
                            "nome_en": "Ice Break",
                            "nome_pt": "Ruptura de Gelo",
                            "descricao_en": "Negate Ice resistance of all foes for 3 turns.",
                            "descricao_pt": "Nega a resistência a Gelo de todos os inimigos por 3 turnos.",
                            "custo_en": "12 SP",
                            "custo_pt": "12 PE",
                            "elemento_en": "Support",
                            "elemento_pt": "Suporte",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 41",
                        "como_obter_pt": "Aprendida no Nível 41",
                        "skill": {
                            "nome_en": "Ice Boost",
                            "nome_pt": "Reforçar Gelo",
                            "descricao_en": "Automatically strengthen Ice skills by 25%.",
                            "descricao_pt": "Fortalece habilidades de Gelo automaticamente em 25%.",
                            "custo_en": None,
                            "custo_pt": None,
                            "elemento_en": "Passive",
                            "elemento_pt": "Passiva",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 63",
                        "como_obter_pt": "Aprendida no Nível 63",
                        "skill": {
                            "nome_en": "Ailment Boost",
                            "nome_pt": "Reforçar Aflição",
                            "descricao_en": "Increase chances (+25%) of inflicting ailments.",
                            "descricao_pt": "Aumenta a chance (+25%) de infligir aflições.",
                            "custo_en": None,
                            "custo_pt": None,
                            "elemento_en": "Passive",
                            "elemento_pt": "Passiva",
                        },
                    },
                ],
            }
        ],
        "equipamentos": [
            {
                "nota_en": "Better than Snow Queen's Whip due to stacking the Persona's Ice Boost and accessory's Ice Amp with Magic Ability. Use Snow Queen's Whip if you prefer Null Fire with Blazing Flame (Saturnus).",
                "nota_pt": "Melhor que Chicote da Neve Real por acumular com o Reforçar Gelo do Persona e Ampliar Gelo do acessório com Habilidade Mágica. Use Chicote da Neve Real se você preferir Anular Fogo com Chama Abrasadora (Saturno).",
                "item": {
                    "categoria_en": "weapon",
                    "categoria_pt": "arma",
                    "nome_en": "Kokuseki Senjin",
                    "nome_pt": "Kokuseki Senjin",
                    "atributos_en": "ATK 425 / HIT 95 / All stats+5/+Magic Ability",
                    "atributos_pt": "ATK 425 / HIT 95 / Todos os atributos+5/+Habilidade Mágica",
                    "como_obter_en": "Mayoido Antiques: Dead Moon's Husk + Black Pillar Shard (Alilat) + 5 Gold Quartz & 5 Ruby.",
                    "como_obter_pt": "Antiquário Mayoido: Carcaça de Lua Morta + Lasca do Pilar Negro (Alilat) + 5 Quartzo Dourado & 5 Rubi.",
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
                    "atributos_pt": "DEF 375 / +Reduz dano físico (G)",
                    "como_obter_en": "Mayoido Antiques: Nihil Black Model + Susano-o's Cloth (Susano-o) + 10 Garnet & 5 Opal.",
                    "como_obter_pt": "Antiquário Mayoido: Modelo Preto Nihil + Tecido de Susano-o (Susano-o) + 10 Granada & 5 Opala.",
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
                    "atributos_en": "DEF 400 / +Reduce magic dmg (high)",
                    "atributos_pt": "DEF 400 / +Reduz dano mágico (G)",
                    "como_obter_en": "Mayoido Antiques: Dead Moon's Husk + Savior's Augite (Messiah) + 10 Diamond & 5 Ruby.",
                    "como_obter_pt": "Antiquário Mayoido: Carcaça de Lua Morta + Augita do Salvador (Messias) + 10 Diamante & 5 Rubi.",
                },
            },
            {
                "nota_en": None,
                "nota_pt": None,
                "item": {
                    "categoria_en": "shoes",
                    "categoria_pt": "sapatos",
                    "nome_en": "Shoes of Light",
                    "nome_pt": "Sapato da Luz",
                    "atributos_en": "EV 135 / +Ali Dance",
                    "atributos_pt": "EV 135 / +Dança de Ali",
                    "como_obter_en": "Mayoido Antiques: Dead Moon's Husk + Savior's Augite (Messiah) + 10 Diamond & 5 Ruby.",
                    "como_obter_pt": "Antiquário Mayoido: Carcaça de Lua Morta + Augita do Salvador (Messias) + 10 Diamante & 5 Rubi.",
                },
            },
            {
                "nota_en": "Overall best option for damage. Consider Blazing Flame (Saturnus) with Snow Queen's Whip for more defensive and consistent damage options rather than burst damage.",
                "nota_pt": "Melhor opção no geral para dano. Considere Chama Abrasadora (Saturno) com Chicote da Neve Real para opções mais defensivas e de dano mais consistente ao invés de dano explosivo.",
                "item": {
                    "categoria_en": "accessory",
                    "categoria_pt": "acessório",
                    "nome_en": "Varna Bracers",
                    "nome_pt": "Braçais de Varna",
                    "atributos_en": "+Ice Amp",
                    "atributos_pt": "+Ampliar Gelo",
                    "como_obter_en": "Mayoido Antiques: Quality Nihil Ore + 2 Garnet & 5 Silver Quartz.",
                    "como_obter_pt": "Antiquário Mayoido: Minério Nihil Bom + 2 Granada & 5 Quartzo Prateado.",
                },
            },
        ],
    },
    {
        "nome": "Aigis",
        "tipo_arma_en": "Gun",
        "tipo_arma_pt": "Arma",
        "wild_card": False,
        "trait": {
            "nome_en": "Phys Amp",
            "nome_pt": "Ampliar Físico",
            "descricao_en": "Greatly strengthens physical skills.",
            "descricao_pt": "Fortalece muito habilidades físicas.",
            "como_obter_en": "Do 6 dorm activities with Aigis during nighttime (3 reading and 3 gardening).",
            "como_obter_pt": "Realize 6 atividades de dormitório com Aigis durante a noite (3 de jardinagem e 3 lendo).",
        },
        "personas": [
            {
                "nome_en": "Palladion / Athena",
                "nome_pt": "Paládio / Atena",
                "arcana_en": "Chariot",
                "arcana_pt": "Carruagem",
                "estagio": 1,
                "skills": [
                    {
                        "como_obter_en": "Learned at Level 72",
                        "como_obter_pt": "Aprendida no Nível 72",
                        "skill": {
                            "nome_en": "Akasha Arts",
                            "nome_pt": "Arte Akáshica",
                            "descricao_en": "Deals heavy Strike damage to all foes (1-2 hits).",
                            "descricao_pt": "Causa dano Contundente pesado a todos os inimigos (1 a 2 acertos).",
                            "custo_en": "22% HP",
                            "custo_pt": "22% PV",
                            "elemento_en": "Strike",
                            "elemento_pt": "Contundente",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 64",
                        "como_obter_pt": "Aprendida no Nível 64",
                        "skill": {
                            "nome_en": "Primal Force",
                            "nome_pt": "Força Primitiva",
                            "descricao_en": "Deals severe Pierce damage to 1 foe.",
                            "descricao_pt": "Causa dano Perfurante severo a 1 inimigo.",
                            "custo_en": "21% HP",
                            "custo_pt": "21% PV",
                            "elemento_en": "Pierce",
                            "elemento_pt": "Perfurante",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 56",
                        "como_obter_pt": "Aprendida no Nível 56",
                        "skill": {
                            "nome_en": "Diarahan",
                            "nome_pt": "Diarahan",
                            "descricao_en": "Fully restores 1 ally's HP.",
                            "descricao_pt": "Restaura completamente os PV de 1 aliado.",
                            "custo_en": "20 SP",
                            "custo_pt": "20 PE",
                            "elemento_en": "Recovery",
                            "elemento_pt": "Recuperação",
                        },
                    },
                    {
                        "como_obter_en": "Innate",
                        "como_obter_pt": "Inata",
                        "skill": {
                            "nome_en": "Dekunda",
                            "nome_pt": "Dekunda",
                            "descricao_en": "Nullify stat debuffs for all allies.",
                            "descricao_pt": "Anula os decréscimos de atributos de todos os aliados.",
                            "custo_en": "10 SP",
                            "custo_pt": "10 PE",
                            "elemento_en": "Support",
                            "elemento_pt": "Suporte",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 49",
                        "como_obter_pt": "Aprendida no Nível 49",
                        "skill": {
                            "nome_en": "Matarukaja",
                            "nome_pt": "Matarukaja",
                            "descricao_en": "Increases party's Attack (+40%) for 3 turns.",
                            "descricao_pt": "Aumenta o Ataque do grupo (+40%) por 3 turnos.",
                            "custo_en": "24 SP",
                            "custo_pt": "24 PE",
                            "elemento_en": "Support",
                            "elemento_pt": "Suporte",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 40",
                        "como_obter_pt": "Aprendida no Nível 40",
                        "skill": {
                            "nome_en": "Marakukaja",
                            "nome_pt": "Marakukaja",
                            "descricao_en": "Increases party's Defense (+40%) for 3 turns.",
                            "descricao_pt": "Aumenta a Defesa do grupo (+40%) por 3 turnos.",
                            "custo_en": "24 SP",
                            "custo_pt": "24 PE",
                            "elemento_en": "Support",
                            "elemento_pt": "Suporte",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 76",
                        "como_obter_pt": "Aprendida no Nível 76",
                        "skill": {
                            "nome_en": "Resist Phys",
                            "nome_pt": "Resistir Físico",
                            "descricao_en": "Increase resistance to physical damage. Negates physical weaknesses.",
                            "descricao_pt": "Resiste mais a dano físico. Nega fraqueza a dano físico.",
                            "custo_en": None,
                            "custo_pt": None,
                            "elemento_en": "Passive",
                            "elemento_pt": "Passiva",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 68",
                        "como_obter_pt": "Aprendida no Nível 68",
                        "skill": {
                            "nome_en": "Enduring Soul",
                            "nome_pt": "Alma Pertinaz",
                            "descricao_en": "Survive a fatal blow with HP fully recovered.",
                            "descricao_pt": "Resiste a um golpe fatal e recupera os PV completamente.",
                            "custo_en": None,
                            "custo_pt": None,
                            "elemento_en": "Passive",
                            "elemento_pt": "Passiva",
                        },
                    },
                ],
            }
        ],
        "equipamentos": [
            {
                "nota_en": None,
                "nota_pt": None,
                "item": {
                    "categoria_en": "weapon",
                    "categoria_pt": "arma",
                    "nome_en": "Metatronius",
                    "nome_pt": "Metatronius",
                    "atributos_en": "ATK 450 / HIT 93 / All stats+5/+Arms Master",
                    "atributos_pt": "ATK 450 / HIT 93 / Todos os atributos+5/+Domínio Armígero",
                    "como_obter_en": "Mayoido Antiques: Dead Moon's Husk + Contract Angel Wing (Metatron) + 5 Gold Quartz & 10 Diamond.",
                    "como_obter_pt": "Antiquário Mayoido: Carcaça da Lua Morta + Asa do Anjo Escriba (Metatron) + 5 Quartzo Dourado & 10 Diamante.",
                },
            },
            {
                "nota_en": "Makes Insta-Heal useless, giving you 1 more Skill slot (such as for Dekunda).",
                "nota_pt": "Torna Insta-Heal inútil, te concedendo 1 espaço de habilidade a mais (como para Dekunda).",
                "item": {
                    "categoria_en": "armor",
                    "categoria_pt": "armadura",
                    "nome_en": "Soul of Athena",
                    "nome_pt": "Alma de Atena",
                    "atributos_en": "DEF 400 / +Null all ailments",
                    "atributos_pt": "DEF 400 / +Anula todas as aflições",
                    "como_obter_en": "Mayoido Antiques: Nihil White Model + Jaw of Death (Thanatos) + 10 Diamond & 3 Ruby.",
                    "como_obter_pt": "Antiquário Mayoido: Modelo Branco Nihil + Mandíbula da Morte (Tânato) + 10 Diamante & 3 Rubi.",
                },
            },
            {
                "nota_en": None,
                "nota_pt": None,
                "item": {
                    "categoria_en": "shoes",
                    "categoria_pt": "sapatos",
                    "nome_en": "Swan Legs",
                    "nome_pt": "Pernas de Cisne",
                    "atributos_en": "EV 125 / +Magic evasion (high)",
                    "atributos_pt": "EV 125 / +Evita dano mágico (G)",
                    "como_obter_en": "Mayoido Antiques: Nihil White Model + Goddess Water Lily (Lakshmi) + 10 Diamond & 3 Ruby.",
                    "como_obter_pt": "Antiquário Mayoido: Modelo Branco Nihil + Nenúfar da Deusa (Lakshmi) + 10 Diamante & 3 Rubi.",
                },
            },
            {
                "nota_en": "Better than Ekasha Gada Bracers due to Aigis's Theurgies being of the Pierce affinity.",
                "nota_pt": "Melhor que Braçais da Gada devido às Teurgias de Aigis serem da afinidade Perfurante.",
                "item": {
                    "categoria_en": "accessory",
                    "categoria_pt": "acessório",
                    "nome_en": "Vijaya Bracers",
                    "nome_pt": "Braçais de Vijaya",
                    "atributos_en": "+Pierce Amp",
                    "atributos_pt": "+Ampliar Perfuração",
                    "como_obter_en": "Mayoido Antiques: Nihil Prime Ore + 2 Gold Quartz & 5 Opal.",
                    "como_obter_pt": "Antiquário Mayoido: Minério Nihil Superior + 2 Quartzo Dourado & 5 Opala.",
                },
            },
        ],
    },
    {
        "nome": "Koromaru",
        "tipo_arma_en": "Knife",
        "tipo_arma_pt": "Faca",
        "wild_card": False,
        "trait": {
            "nome_en": "Auto Masukunda",
            "nome_pt": "Auto Masukunda",
            "descricao_en": "Lowers all foes' Accuracy/Evasion for 3 turns at the start of battle.",
            "descricao_pt": "Diminui Prec./Evasão dos inimigos por 3 turnos no início da batalha.",
            "como_obter_en": "Do 6 dorm activities with Koromaru during nighttime (3 brushing and 3 watching DVD).",
            "como_obter_pt": "Realize 6 atividades de dormitório com Koromaru durante a noite (3 escovando e 3 assistindo DVD).",
        },
        "personas": [
            {
                "nome_en": "Cerberus",
                "nome_pt": "Cérbero",
                "arcana_en": "Strength",
                "arcana_pt": "Força",
                "estagio": 1,
                "skills": [
                    {
                        "como_obter_en": "Learned at Level 39",
                        "como_obter_pt": "Aprendida no Nível 39",
                        "skill": {
                            "nome_en": "Getsu-ei",
                            "nome_pt": "Getsu-ei",
                            "descricao_en": "Deals medium Slash damage to 1 foe. More damage closer to full moon.",
                            "descricao_pt": "Causa dano Cortante médio a 1 inimigo. Causa mais dano perto da lua cheia.",
                            "custo_en": "13% HP",
                            "custo_pt": "13% PV",
                            "elemento_en": "Slash",
                            "elemento_pt": "Cortante",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 67",
                        "como_obter_pt": "Aprendida no Nível 67",
                        "skill": {
                            "nome_en": "Maeigaon",
                            "nome_pt": "Maeigaon",
                            "descricao_en": "Deals heavy Dark damage to all foes.",
                            "descricao_pt": "Causa dano de Trevas pesado a todos os inimigos.",
                            "custo_en": "25 SP",
                            "custo_pt": "25 PE",
                            "elemento_en": "Dark",
                            "elemento_pt": "Trevas",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 56",
                        "como_obter_pt": "Aprendida no Nível 56",
                        "skill": {
                            "nome_en": "Maragidyne",
                            "nome_pt": "Maragidyne",
                            "descricao_en": "Deals heavy Fire damage to all foes.",
                            "descricao_pt": "Causa dano de Fogo pesado a todos os inimigos.",
                            "custo_en": "24 SP",
                            "custo_pt": "24 PE",
                            "elemento_en": "Fire",
                            "elemento_pt": "Fogo",
                        },
                    },
                    {
                        "como_obter_en": "Innate",
                        "como_obter_pt": "Inata",
                        "skill": {
                            "nome_en": "Revolution",
                            "nome_pt": "Revolução",
                            "descricao_en": "Greatly increases critical rate for all allies and foes for 3 turns.",
                            "descricao_pt": "Aumenta muito a taxa de crítico dos aliados e inimigos por 3 turnos.",
                            "custo_en": "14 SP",
                            "custo_pt": "14 PE",
                            "elemento_en": "Support",
                            "elemento_pt": "Suporte",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 77",
                        "como_obter_pt": "Aprendida no Nível 77",
                        "skill": {
                            "nome_en": "Debilitate",
                            "nome_pt": "Debilitação",
                            "descricao_en": "Decreases 1 foe's Attack, Defense and Accuracy/Evasion for 3 turns.",
                            "descricao_pt": "Diminui Ataque, Defesa e Precisão/Evasão de 1 inimigo por 3 turnos.",
                            "custo_en": "36 SP",
                            "custo_pt": "36 PE",
                            "elemento_en": "Support",
                            "elemento_pt": "Suporte",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 63",
                        "como_obter_pt": "Aprendida no Nível 63",
                        "skill": {
                            "nome_en": "Masukukaja",
                            "nome_pt": "Masukukaja",
                            "descricao_en": "Increases party's Accuracy/Evasion for 3 turns.",
                            "descricao_pt": "Aumenta Precisão/Evasão do grupo por 3 turnos.",
                            "custo_en": "24 SP",
                            "custo_pt": "24 PE",
                            "elemento_en": "Support",
                            "elemento_pt": "Suporte",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 73",
                        "como_obter_pt": "Aprendida no Nível 73",
                        "skill": {
                            "nome_en": "Dark Amp",
                            "nome_pt": "Ampliar Trevas",
                            "descricao_en": "Automatically strengthen Dark skills by 50%. Can stack.",
                            "descricao_pt": "Fortalece habilidades de Trevas automaticamente em 50%. Acumula.",
                            "custo_en": None,
                            "custo_pt": None,
                            "elemento_en": "Passive",
                            "elemento_pt": "Passiva",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 70",
                        "como_obter_pt": "Aprendida no Nível 70",
                        "skill": {
                            "nome_en": "Fire Amp",
                            "nome_pt": "Ampliar Fogo",
                            "descricao_en": "Automatically strengthen Fire skills by 50%. Can stack.",
                            "descricao_pt": "Fortalece habilidades de Fogo automaticamente em 50%. Acumula.",
                            "custo_en": None,
                            "custo_pt": None,
                            "elemento_en": "Passive",
                            "elemento_pt": "Passiva",
                        },
                    },
                ],
            }
        ],
        "equipamentos": [
            {
                "nota_en": "Swap to Tyrant Knife (Dark Boost) if focusing purely on Dark damage.",
                "nota_pt": "Troque por Faca do Tirano (Reforçar Trevas) se focar apenas em dano de Trevas.",
                "item": {
                    "categoria_en": "weapon",
                    "categoria_pt": "arma",
                    "nome_en": "Vajra",
                    "nome_pt": "Vajra",
                    "atributos_en": "ATK 410 / HIT 96 / All stats+9/+Ali Dance",
                    "atributos_pt": "ATK 410 / HIT 96 / Todos os atributos+9/+Dança de Ali",
                    "como_obter_en": "Mayoido Antiques: Dead Moon's Husk + Carnage King's Gear (Asura) + 5 Gold Quartz & 10 Diamond.",
                    "como_obter_pt": "Antiquário Mayoido: Carcaça de Lua Morta + Arma do Rei da Chacina (Asura) + 5 Quartzo Dourado & 10 Diamante.",
                },
            },
            {
                "nota_en": None,
                "nota_pt": None,
                "item": {
                    "categoria_en": "armor",
                    "categoria_pt": "armadura",
                    "nome_en": "Aura Dog Suit",
                    "nome_pt": "Roupa Canina Aura",
                    "atributos_en": "DEF 380 / Endurance+5/+Null Light",
                    "atributos_pt": "DEF 380 / Resistência+5/+Anular Luz",
                    "como_obter_en": "Mayoido Antiques: Nihil Black Model + Wisdom King's Locks (Atavaka) + 10 Diamond & 3 Ruby.",
                    "como_obter_pt": "Antiquário Mayoido: Modelo Preto Nihil + Madeixas do Rei Sábio (Atavaka) + 10 Diamante & 3 Rubi.",
                },
            },
            {
                "nota_en": None,
                "nota_pt": None,
                "item": {
                    "categoria_en": "shoes",
                    "categoria_pt": "sapatos",
                    "nome_en": "Bare Paws",
                    "nome_pt": "Patas Nuas",
                    "atributos_en": "EV 125",
                    "atributos_pt": "EV 125",
                    "como_obter_en": "Innate (Koromaru cannot equip shoes).",
                    "como_obter_pt": "Inato (Koromaru não pode equipar sapatos).",
                },
            },
            {
                "nota_en": "Helps with Koromaru's magic and support spam.",
                "nota_pt": "Ajuda com o spam mágico e de suporte do Koromaru.",
                "item": {
                    "categoria_en": "accessory",
                    "categoria_pt": "acessório",
                    "nome_en": "Chakra Ring",
                    "nome_pt": "Anel de Chacra",
                    "atributos_en": "+Spell Master",
                    "atributos_pt": "+Domínio Mágico",
                    "como_obter_en": "Mayoido Antiques: Dead Moon's Husk + Carnage King's Gear (Asura) + 7 Opal & 2 Ruby.",
                    "como_obter_pt": "Antiquário Mayoido: Carcaça de Lua Morta + Arma do Rei da Chacina (Asura) + 7 Opala & 2 Rubi.",
                },
            },
        ],
    },
    {
        "nome": "Ken Amada",
        "tipo_arma_en": "Spear",
        "tipo_arma_pt": "Lança",
        "wild_card": False,
        "trait": {
            "nome_en": "Spirit Restore",
            "nome_pt": "Restaurar Espírito",
            "descricao_en": "Automatically recover 10 SP each turn in battle.",
            "descricao_pt": "Recupera automaticamente 10 PE a cada turno em batalha.",
            "como_obter_en": "Do 6 dorm activities with Ken during nighttime (3 brewing coffee and 3 watching DVD).",
            "como_obter_pt": "Realize 6 atividades de dormitório com Ken durante a noite (3 preparando café e 3 assistindo DVD).",
        },
        "personas": [
            {
                "nome_en": "Nemesis / Kala-Nemi",
                "nome_pt": "Nêmesis / Kala-Nemi",
                "arcana_en": "Justice",
                "arcana_pt": "Justiça",
                "estagio": 1,
                "skills": [
                    {
                        "como_obter_en": "Learned at Level 51",
                        "como_obter_pt": "Aprendida no Nível 51",
                        "skill": {
                            "nome_en": "Vile Assault",
                            "nome_pt": "Assalto Perverso",
                            "descricao_en": "Deals heavy Pierce damage to 1 foe. More damage (+50%) to downed foe.",
                            "descricao_pt": "Causa dano Perfurante pesado a 1 inimigo. Causa mais dano (+50%) a inimigos caídos.",
                            "custo_en": "16% HP",
                            "custo_pt": "16% PV",
                            "elemento_en": "Pierce",
                            "elemento_pt": "Perfurante",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 55",
                        "como_obter_pt": "Aprendida no Nível 55",
                        "skill": {
                            "nome_en": "Ziodyne",
                            "nome_pt": "Ziodyne",
                            "descricao_en": "Deals heavy Elec damage to 1 foe. Low chance (15%) of inflicting Shock.",
                            "descricao_pt": "Causa dano de Raio pesado a 1 inimigo. Baixa chance (15%) de infligir Choque.",
                            "custo_en": "14 SP",
                            "custo_pt": "14 PE",
                            "elemento_en": "Elec",
                            "elemento_pt": "Raio",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 68",
                        "como_obter_pt": "Aprendida no Nível 68",
                        "skill": {
                            "nome_en": "Makougaon",
                            "nome_pt": "Makougaon",
                            "descricao_en": "Deals heavy Light damage to all foes.",
                            "descricao_pt": "Causa dano de Luz pesado a todos os inimigos.",
                            "custo_en": "25 SP",
                            "custo_pt": "25 PE",
                            "elemento_en": "Light",
                            "elemento_pt": "Luz",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 64",
                        "como_obter_pt": "Aprendida no Nível 64",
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
                        "como_obter_en": "Innate",
                        "como_obter_pt": "Inata",
                        "skill": {
                            "nome_en": "Dekaja",
                            "nome_pt": "Dekaja",
                            "descricao_en": "Nullify stat buffs for all foes.",
                            "descricao_pt": "Anula os acréscimos de atributos de todos os inimigos.",
                            "custo_en": "10 SP",
                            "custo_pt": "10 PE",
                            "elemento_en": "Support",
                            "elemento_pt": "Suporte",
                        },
                    },
                    {
                        "como_obter_en": "Innate",
                        "como_obter_pt": "Inata",
                        "skill": {
                            "nome_en": "Makarakarn",
                            "nome_pt": "Makarakarn",
                            "descricao_en": "Erect a barrier that repels 1 (non-Almighty) magic attack for 1 ally.",
                            "descricao_pt": "Ergue uma barreira que reflete 1 ataque mágico (não-Onipotente) contra 1 aliado.",
                            "custo_en": "24 SP",
                            "custo_pt": "24 PE",
                            "elemento_en": "Support",
                            "elemento_pt": "Suporte",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 42",
                        "como_obter_pt": "Aprendida no Nível 42",
                        "skill": {
                            "nome_en": "Tetrakarn",
                            "nome_pt": "Tetrakarn",
                            "descricao_en": "Erect a barrier that repels 1 physical attack for 1 ally.",
                            "descricao_pt": "Ergue uma barreira que reflete 1 ataque físico contra 1 aliado.",
                            "custo_en": "24 SP",
                            "custo_pt": "24 PE",
                            "elemento_en": "Support",
                            "elemento_pt": "Suporte",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 72",
                        "como_obter_pt": "Aprendida no Nível 72",
                        "skill": {
                            "nome_en": "Light Amp",
                            "nome_pt": "Ampliar Luz",
                            "descricao_en": "Automatically strengthen Light skills by 50%. Can stack.",
                            "descricao_pt": "Fortalece automaticamente habilidades de Luz em 50%. Acumula.",
                            "custo_en": None,
                            "custo_pt": None,
                            "elemento_en": "Passive",
                            "elemento_pt": "Passiva",
                        },
                    },
                ],
            }
        ],
        "equipamentos": [
            {
                "nota_en": "Better than Pinaka (+100 HP and SP) as it synergizes better with Ken's Theurgy condition, which requires him to be below 50% of his max SP (made harder by the extra SP from Pinaka), while also granting Elec Amp.",
                "nota_pt": "Melhor do que Pinaka (+100 PV e PE) por sinergizar melhor com o requisito de Teurgia de Ken, que exige que ele esteja abaixo de 50% dos PE totais (algo dificultado pelos PE extras concedidos pela arma), além de conceder Ampliar Raio.",
                "item": {
                    "categoria_en": "weapon",
                    "categoria_pt": "arma",
                    "nome_en": "Gungnir",
                    "nome_pt": "Gungnir",
                    "atributos_en": "ATK 400 / HIT 99 / Magic+5/+Elec Amp",
                    "atributos_pt": "ATK 400 / HIT 99 / Magia+5/+Ampliar Raio",
                    "como_obter_en": "Mayoido Antiques: Dead Moon's Husk + Eyepatch of Wisdom (Odin) + 5 Gold Quartz & 3 Ruby.",
                    "como_obter_pt": "Antiquário Mayoido: Carcaça de Lua Morta + Tapa-olho do Sábio (Odin) + 5 Quartzo Dourado & 3 Rubi.",
                },
            },
            {
                "nota_en": None,
                "nota_pt": None,
                "item": {
                    "categoria_en": "armor",
                    "categoria_pt": "armadura",
                    "nome_en": "Armor of Light",
                    "nome_pt": "Armadura da Luz",
                    "atributos_en": "DEF 400 / +Reduce magic dmg (high)",
                    "atributos_pt": "DEF 400 / +Reduz dano mágico (G)",
                    "como_obter_en": "Mayoido Antiques: Dead Moon's Husk + Savior's Augite (Messiah) + 10 Diamond & 5 Ruby.",
                    "como_obter_pt": "Antiquário Mayoido: Carcaça de Lua Morta + Augita do Salvador (Messias) + 10 Diamante & 5 Rubi.",
                },
            },
            {
                "nota_en": None,
                "nota_pt": None,
                "item": {
                    "categoria_en": "shoes",
                    "categoria_pt": "sapatos",
                    "nome_en": "Shoes of Light",
                    "nome_pt": "Sapato da Luz",
                    "atributos_en": "EV 135 / +Ali Dance",
                    "atributos_pt": "EV 135 / +Dança de Ali",
                    "como_obter_en": "Mayoido Antiques: Dead Moon's Husk + Savior's Augite (Messiah) + 10 Diamond & 5 Ruby.",
                    "como_obter_pt": "Antiquário Mayoido: Carcaça de Lua Morta + Augita do Salvador (Messias) + 10 Diamante & 5 Rubi.",
                },
            },
            {
                "nota_en": "Defense-oriented, nullifing his weakness.",
                "nota_pt": "Orientado para defesa, anulando sua fraqueza.",
                "item": {
                    "categoria_en": "accessory",
                    "categoria_pt": "acessório",
                    "nome_en": "Ring of Darkness",
                    "nome_pt": "Anel da Escuridão",
                    "atributos_en": "+Null Dark",
                    "atributos_pt": "+Anular Trevas",
                    "como_obter_en": "Mayoido Antiques: Nihil White Model + Jaw of Death (Thanatos) + 5 Diamond & 2 Ruby.",
                    "como_obter_pt": "Antiquário Mayoido: Modelo Branco Nihil + Mandíbula da Morte (Tânato) + 5 Diamante & 2 Rubi.",
                },
            },
            {
                "nota_en": "For Light magic damage-focused build.",
                "nota_pt": "Para builds focadas em dano mágico de Luz.",
                "item": {
                    "categoria_en": "accessory",
                    "categoria_pt": "acessório",
                    "nome_en": "Light Bracers",
                    "nome_pt": "Braçais de Luz",
                    "atributos_en": "+Light Boost",
                    "atributos_pt": "+Reforçar Luz",
                    "como_obter_en": "Mayoido Antiques: AS Generic Material + 5 Black Quartz.",
                    "como_obter_pt": "Antiquário Mayoido: Material Genérico AS + 5 Quartzo Negro.",
                },
            },
            {
                "nota_en": "For Elec magic damage-focused build.",
                "nota_pt": "Para builds focadas em dano mágico de Raio.",
                "item": {
                    "categoria_en": "accessory",
                    "categoria_pt": "acessório",
                    "nome_en": "Thunder Bracers",
                    "nome_pt": "Braçais do Trovão",
                    "atributos_en": "+Elec Boost",
                    "atributos_pt": "+Reforçar Raio",
                    "como_obter_en": "Mayoido Antiques: Nihil Ore + 5 Black Quartz.",
                    "como_obter_pt": "Antiquário Mayoido: Minério Nihil + 5 Quartzo Negro.",
                },
            },
        ],
    },
    {
        "nome": "Shinjiro Aragaki",
        "tipo_arma_en": "Axe",
        "tipo_arma_pt": "Machado",
        "wild_card": False,
        "trait": {
            "nome_en": "Auto Heat Riser",
            "nome_pt": "Auto Altercação",
            "descricao_en": "Temporarily increases all stats (+40%) of self at the start of battle.",
            "descricao_pt": "Aumenta temporariamente todos os atributos (+40%) de si mesmo no início da batalha.",
            "como_obter_en": "Do 6 dorm activities with Shinjiro during nighttime (3 cooking and 3 gardening).",
            "como_obter_pt": "Realize 6 atividades de dormitório com Shinjiro durante a noite (3 cozinhando e 3 de jardinagem).",
        },
        "personas": [
            {
                "nome_en": "Castor",
                "nome_pt": "Castor",
                "arcana_en": "Hierophant",
                "arcana_pt": "Hierofante",
                "estagio": 1,
                "skills": [
                    {
                        "como_obter_en": "Learned at Level 63",
                        "como_obter_pt": "Aprendida no Nível 63",
                        "skill": {
                            "nome_en": "God's Hand",
                            "nome_pt": "Mão Divina",
                            "descricao_en": "Deals massive Strike damage to 1 foe.",
                            "descricao_pt": "Causa dano Contundente massivo a 1 inimigo.",
                            "custo_en": "25% HP",
                            "custo_pt": "25% PV",
                            "elemento_en": "Strike",
                            "elemento_pt": "Contundente",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 66",
                        "como_obter_pt": "Aprendida no Nível 66",
                        "skill": {
                            "nome_en": "Akasha Arts",
                            "nome_pt": "Arte Akáshica",
                            "descricao_en": "Deals heavy Strike damage to all foes (1-2 hits).",
                            "descricao_pt": "Causa dano Contundente pesado a todos os inimigos (1 a 2 acertos).",
                            "custo_en": "22% HP",
                            "custo_pt": "22% PV",
                            "elemento_en": "Strike",
                            "elemento_pt": "Contundente",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 59",
                        "como_obter_pt": "Aprendida no Nível 59",
                        "skill": {
                            "nome_en": "Debilitate",
                            "nome_pt": "Debilitação",
                            "descricao_en": "Decreases 1 foe's Attack, Defense and Accuracy/Evasion for 3 turns.",
                            "descricao_pt": "Diminui Ataque, Defesa e Precisão/Evasão de 1 inimigo por 3 turnos.",
                            "custo_en": "36 SP",
                            "custo_pt": "36 PE",
                            "elemento_en": "Support",
                            "elemento_pt": "Suporte",
                        },
                    },
                    {
                        "como_obter_en": "Innate",
                        "como_obter_pt": "Inata",
                        "skill": {
                            "nome_en": "Bloody Charge",
                            "nome_pt": "Carga Sangrenta",
                            "descricao_en": "Consumes HP to increase critical rate (+7%) and next physical attack damage (+130%).",
                            "descricao_pt": "Consome PV para elevar o dano (+130%) e a aumentar a taxa de crít. (+7%) do próx. ataque físico.",
                            "custo_en": "40% HP",
                            "custo_pt": "40% PV",
                            "elemento_en": "Support",
                            "elemento_pt": "Suporte",
                        },
                    },
                    {
                        "como_obter_en": "Innate",
                        "como_obter_pt": "Inata",
                        "skill": {
                            "nome_en": "Endure",
                            "nome_pt": "Perseverança",
                            "descricao_en": "Survive a fatal blow with 1 HP remaining.",
                            "descricao_pt": "Resiste a um golpe fatal e fica com 1 PV.",
                            "custo_en": None,
                            "custo_pt": None,
                            "elemento_en": "Passive",
                            "elemento_pt": "Passiva",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 51",
                        "como_obter_pt": "Aprendida no Nível 51",
                        "skill": {
                            "nome_en": "High Counter",
                            "nome_pt": "Represália",
                            "descricao_en": "20% chance of reflecting physical skills. Does not stack.",
                            "descricao_pt": "20% de chance de refletir habilidades físicas. Não acumula.",
                            "custo_en": None,
                            "custo_pt": None,
                            "elemento_en": "Passive",
                            "elemento_pt": "Passiva",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 70",
                        "como_obter_pt": "Aprendida no Nível 70",
                        "skill": {
                            "nome_en": "Firm Stance",
                            "nome_pt": "Postura Firme",
                            "descricao_en": "Reduces incoming damage by half, but cannot dodge any attacks.",
                            "descricao_pt": "Reduz o dano recebido pela metade, mas impede de esquivar dos ataques.",
                            "custo_en": None,
                            "custo_pt": None,
                            "elemento_en": "Passive",
                            "elemento_pt": "Passiva",
                        },
                    },
                    {
                        "como_obter_en": "Learned at Level 44",
                        "como_obter_pt": "Aprendida no Nível 44",
                        "skill": {
                            "nome_en": "Regenerate 3",
                            "nome_pt": "Regeneração 3",
                            "descricao_en": "Automatically recover 6% of max HP each turn in battle.",
                            "descricao_pt": "Automaticamente recupera 6% dos PV máximos a cada turno em batalha.",
                            "custo_en": None,
                            "custo_pt": None,
                            "elemento_en": "Passive",
                            "elemento_pt": "Passiva",
                        },
                    },
                ],
            }
        ],
        "equipamentos": [
            {
                "nota_en": None,
                "nota_pt": None,
                "item": {
                    "categoria_en": "weapon",
                    "categoria_pt": "arma",
                    "nome_en": "Celtis",
                    "nome_pt": "Celtis",
                    "atributos_en": "ATK 220 / HIT 90 / +Strike Boost",
                    "atributos_pt": "ATK 220 / HIT 90 / +Reforçar Contusão",
                    "como_obter_en": "Mayoido Antiques: Quality Nihil Blade + 5 Topaz & 5 Onyx.",
                    "como_obter_pt": "Antiquário Mayoido: Lâmina Nihil Boa + 5 Topázio & 5 Ônix.",
                },
            },
            {
                "nota_en": None,
                "nota_pt": None,
                "item": {
                    "categoria_en": "armor",
                    "categoria_pt": "armadura",
                    "nome_en": "Armor of Light",
                    "nome_pt": "Armadura da Luz",
                    "atributos_en": "DEF 400 / +Reduce magic dmg (high)",
                    "atributos_pt": "DEF 400 / +Reduz dano mágico (G)",
                    "como_obter_en": "Mayoido Antiques: Dead Moon's Husk + Savior's Augite (Messiah) + 10 Diamond & 5 Ruby.",
                    "como_obter_pt": "Antiquário Mayoido: Carcaça de Lua Morta + Augita do Salvador (Messias) + 10 Diamante & 5 Rubi.",
                },
            },
            {
                "nota_en": "Firm Stance prevents Shinjiro from benefiting from Shoes of Light's Ali Dance, so it is recommended to build him offensively like Junpei.",
                "nota_pt": "Postura Firme impede Shinjiro de aproveitar a Dança de Ali dos Sapatos da Luz, por isso é recomendável usá-lo de forma ofensiva como Junpei.",
                "item": {
                    "categoria_en": "shoes",
                    "categoria_pt": "sapatos",
                    "nome_en": "Dragon Boots",
                    "nome_pt": "Bota de Dragão",
                    "atributos_en": "EV 108 / +Auto Tarukabellion",
                    "atributos_pt": "EV 108 / +Auto Insurreição",
                    "como_obter_en": "Mayoido Antiques: Prime Nihil Cloth + 3 Emerald & 1 Gold Quartz.",
                    "como_obter_pt": "Antiquário Mayoido: Tecido Nihil Superior + 3 Esmeralda & 1 Quartzo Dourado.",
                },
            },
            {
                "nota_en": "Completes the physical build by stacking Strike Amp with Celtis's Strike Boost.",
                "nota_pt": "Completa a build física acumulando Ampliar Contusão com o Reforçar Contusão da arma (Celtis).",
                "item": {
                    "categoria_en": "accessory",
                    "categoria_pt": "acessório",
                    "nome_en": "Ekasha Gada Bracers",
                    "nome_pt": "Braçais de Gada",
                    "atributos_en": "+Strike Amp",
                    "atributos_pt": "+Ampliar Contusão",
                    "como_obter_en": "Mayoido Antiques: Prime Nihil Ore + 2 Gold Quartz & 5 Opal.",
                    "como_obter_pt": "Antiquário Mayoido: Minério Nihil Superior + 2 Quartzo Dourado & 5 Opala.",
                },
            },
            {
                "nota_en": "Increases Shinjiro's survivability and lets him deal more damage before needing healing or dropping to risky HP levels.",
                "nota_pt": "Aumenta a sobrevivência de Shinji e permite que ele cause mais dano antes de precisar ser curado ou ficar com PV em risco.",
                "item": {
                    "categoria_en": "accessory",
                    "categoria_pt": "acessório",
                    "nome_en": "Rudra Ring",
                    "nome_pt": "Anel de Rudra",
                    "atributos_en": "+Arms Master",
                    "atributos_pt": "+Domínio Armígero",
                    "como_obter_en": "Mayoido Antiques: Dead Moon's Husk + Destroyer's Drums (Shiva) + 7 Opal & 2 Ruby.",
                    "como_obter_pt": "Antiquário Mayoido: Carcaça de Lua Morta + Damrus do Destruidor (Shiva) + 7 Opala & 2 Rubi.",
                },
            },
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
                "nome_en": "Tomoe / Suzuka Gongen / Haraedo-no-Okami",
                "nome_pt": "Tomoe / Suzuka Gongen / Haraedo-no-Okami",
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
        "nome": "Joker",
        "tipo_arma_en": "Knife",
        "tipo_arma_pt": "Faca",
        "wild_card": True,
        "trait": None,
        "personas": [],
        "equipamentos": [],
    },
    {
        "nome": "Skull",
        "tipo_arma_en": "Bludgeon",
        "tipo_arma_pt": "Clava",
        "wild_card": False,
        "trait": None,
        "personas": [
            {
                "nome_en": "Captain Kidd / Seiten Taisei / William",
                "nome_pt": "Capitão Kidd / Seiten Taisei / William",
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
                    "atributos_pt": "ATK 324 / ACC 90 / Dano de Raio +25%",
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
