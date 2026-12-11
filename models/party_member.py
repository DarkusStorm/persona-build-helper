import sqlite3
from typing import Any

from models.database import Database
from models.equipamento import Equipamento


class PartyMember:
    @staticmethod
    def criar(
        game_id: str,
        nome: str,
        tipo_arma_en: str,
        tipo_arma_pt: str,
        wild_card: bool = False,
        trait_id: int | None = None,
    ) -> int | None:
        query = """
            INSERT INTO party_member (game_id, nome, tipo_arma_en, tipo_arma_pt, wild_card, trait_id)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        with Database() as db:
            cursor = db.executar(
                query, (game_id, nome, tipo_arma_en, tipo_arma_pt, int(wild_card), trait_id)
            )
            return cursor.lastrowid

    @staticmethod
    def buscar_por_jogo(game_id: str) -> list[sqlite3.Row]:
        query = "SELECT * FROM party_member WHERE game_id = ? ORDER BY id ASC"
        with Database() as db:
            return db.buscar_tudo(query, (game_id,))

    @staticmethod
    def buscar_por_id(member_id: int) -> sqlite3.Row | None:
        query = "SELECT * FROM party_member WHERE id = ?"
        with Database() as db:
            return db.buscar_um(query, (member_id,))

    @staticmethod
    def buscar_build_completa(member_id: int) -> dict[str, Any] | None:
        with Database() as db:
            membro = db.buscar_um(
                """
                SELECT
                    pm.*,
                    t.nome_en AS trait_nome_en,
                    t.nome_pt AS trait_nome_pt,
                    t.descricao_en AS trait_desc_en,
                    t.descricao_pt AS trait_desc_pt,
                    t.como_obter_en AS trait_obter_en,
                    t.como_obter_pt AS trait_obter_pt
                FROM party_member pm
                LEFT JOIN trait t ON pm.trait_id = t.id
                WHERE pm.id = ?
                """,
                (member_id,),
            )
            if not membro:
                return None

            equipamentos = Equipamento.buscar_por_membro(member_id)

            personas_rows = db.buscar_tudo(
                """
                SELECT
                    p.*,
                    t.nome_en AS trait_nome_en,
                    t.nome_pt AS trait_nome_pt,
                    t.descricao_en AS trait_desc_en,
                    t.descricao_pt AS trait_desc_pt,
                    t.como_obter_en AS trait_obter_en,
                    t.como_obter_pt AS trait_obter_pt
                FROM persona p
                LEFT JOIN trait t ON p.trait_id = t.id
                WHERE p.party_member_id = ?
                ORDER BY p.estagio ASC
                """,
                (member_id,),
            )

            personas_com_skills = []
            for p in personas_rows:
                skills = db.buscar_tudo(
                    """
                    SELECT s.*, ps.como_obter_en, ps.como_obter_pt
                    FROM skill s
                    JOIN persona_skill ps ON s.id = ps.skill_id
                    WHERE ps.persona_id = ?
                    ORDER BY ps.rowid ASC
                    """,
                    (p["id"],),
                )
                personas_com_skills.append({
                    "dados": p,
                    "skills": skills,
                })

            return {
                "membro": membro,
                "equipamentos": equipamentos,
                "personas": personas_com_skills,
            }