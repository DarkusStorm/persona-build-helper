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
from seeds.p3r import DADOS_P3R
from seeds.p4g import DADOS_P4G
from seeds.p5r import DADOS_P5R


def resetar_banco() -> None:
    """Remove o banco anterior (se existir) e recria as tabelas limpas."""
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    init_db(DB_PATH)


def obter_ou_criar_skill(game_id: str, dados_skill: dict) -> int:
    """Evita duplicar skills compartilhadas entre vários personagens."""
    existente = Skill.buscar_por_nome(game_id, dados_skill["nome_en"])
    if existente:
        return existente["id"]

    skill_id = Skill.criar(
        game_id=game_id,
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
                skill_id = obter_ou_criar_skill(game_id, skill_entry["skill"])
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
