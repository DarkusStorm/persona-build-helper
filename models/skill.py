import sqlite3

from models.database import Database


class Skill:
    @staticmethod
    def criar(
        game_id: str,
        nome_en: str,
        nome_pt: str,
        descricao_en: str | None = None,
        descricao_pt: str | None = None,
        custo_en: str | None = None,
        custo_pt: str | None = None,
        elemento_en: str | None = None,
        elemento_pt: str | None = None
    ) -> int | None:
        query = """
            INSERT INTO skill (game_id, nome_en, nome_pt, descricao_en, descricao_pt, custo_en, custo_pt, elemento_en, elemento_pt)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        with Database() as db:
            cursor = db.executar(
                query,
                (game_id, nome_en, nome_pt, descricao_en, descricao_pt, custo_en, custo_pt, elemento_en, elemento_pt),
            )
            return cursor.lastrowid

    @staticmethod
    def buscar_todas() -> list[sqlite3.Row]:
        query = "SELECT * FROM skill ORDER BY nome_en ASC"
        with Database() as db:
            return db.buscar_tudo(query)

    @staticmethod
    def buscar_por_id(game_id: str, skill_id: int) -> sqlite3.Row | None:
        query = "SELECT * FROM skill WHERE game_id = ? AND id = ?"
        with Database() as db:
            return db.buscar_um(query, (game_id, skill_id))

    @staticmethod
    def buscar_por_nome(game_id: str, nome_en: str) -> sqlite3.Row | None:
        """Evitar cadastrar skills repetidas (ex: Garudyne, Maragidyne) entre personagens."""
        query = "SELECT * FROM skill WHERE game_id = ? AND nome_en = ?"
        with Database() as db:
            return db.buscar_um(query, (game_id, nome_en))