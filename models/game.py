import sqlite3

from models.database import Database


class Equipamento:
    @staticmethod
    def criar(
        game_id: str,
        categoria_en: str,
        categoria_pt: str,
        nome_en: str,
        nome_pt: str,
        atributos_en: str | None = None,
        atributos_pt: str | None = None,
        como_obter_en: str | None = None,
        como_obter_pt: str | None = None,
    ) -> int | None:
        query = """
            INSERT INTO equipamento (
                game_id, categoria_en, categoria_pt, nome_en, nome_pt, atributos_en, atributos_pt, como_obter_en, como_obter_pt
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        with Database() as db:
            cursor = db.executar(
                query,
                (game_id, categoria_en, categoria_pt, nome_en, nome_pt, atributos_en, atributos_pt, como_obter_en, como_obter_pt),
            )
            return cursor.lastrowid

    @staticmethod
    def buscar_por_nome(game_id: str, nome_en: str) -> sqlite3.Row | None:
        query = "SELECT * FROM equipamento WHERE game_id = ? AND nome_en = ?"
        with Database() as db:
            return db.buscar_um(query, (game_id, nome_en))

    @staticmethod
    def vincular_membro(
        party_member_id: int,
        equipamento_id: int,
        nota_en: str | None = None,
        nota_pt: str | None = None,
    ) -> None:
        query = """
            INSERT INTO party_member_equipamento (
                party_member_id, equipamento_id, nota_en, nota_pt
            )
            VALUES (?, ?, ?, ?)
        """
        with Database() as db:
            db.executar(query, (party_member_id, equipamento_id, nota_en, nota_pt))

    @staticmethod
    def buscar_por_membro(party_member_id: int) -> list[sqlite3.Row]:
        query = """
            SELECT
                e.*,
                pme.nota_en,
                pme.nota_pt
            FROM equipamento e
            JOIN party_member_equipamento pme ON e.id = pme.equipamento_id
            WHERE pme.party_member_id = ?
            ORDER BY
                CASE e.categoria_en
                    WHEN 'weapon' THEN 1
                    WHEN 'ranged' THEN 2
                    WHEN 'armor' THEN 3
                    WHEN 'shoes' THEN 4
                    WHEN 'accessory' THEN 5
                    ELSE 6
                END,
                pme.rowid ASC
        """
        with Database() as db:
            return db.buscar_tudo(query, (party_member_id,))