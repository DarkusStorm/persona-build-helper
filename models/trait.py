import sqlite3

from models.database import Database


class Trait:
    @staticmethod
    def criar(
        game_id: str,
        nome_en: str,
        nome_pt: str,
        descricao_en: str | None = None,
        descricao_pt: str | None = None,
        como_obter_en: str | None = None,
        como_obter_pt: str | None = None,
    ) -> int | None:
        query = """
            INSERT INTO trait (
                game_id, nome_en, nome_pt, descricao_en, descricao_pt, como_obter_en, como_obter_pt
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        with Database() as db:
            cursor = db.executar(
                query,
                (game_id, nome_en, nome_pt, descricao_en, descricao_pt, como_obter_en, como_obter_pt),
            )
            return cursor.lastrowid

    @staticmethod
    def buscar_por_id(trait_id: int) -> sqlite3.Row | None:
        query = "SELECT * FROM trait WHERE id = ?"
        with Database() as db:
            return db.buscar_um(query, (trait_id,))