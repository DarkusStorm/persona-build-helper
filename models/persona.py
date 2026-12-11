import sqlite3

from models.database import Database


class Persona:
    @staticmethod
    def criar(
        party_member_id: int,
        nome_en: str,
        nome_pt: str,
        arcana_en: str,
        arcana_pt: str,
        estagio: int = 1,
        trait_id: int | None = None
    ) -> int | None:
        query = """
            INSERT INTO persona (party_member_id, nome_en, nome_pt, arcana_en, arcana_pt, estagio, trait_id)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        with Database() as db:
            cursor = db.executar(query, (party_member_id, nome_en, nome_pt, arcana_en, arcana_pt, estagio, trait_id))
            return cursor.lastrowid

    @staticmethod
    def buscar_por_membro(party_member_id: int) -> list[sqlite3.Row]:
        query = """
            SELECT * FROM persona
            WHERE party_member_id = ?
            ORDER BY estagio ASC
        """
        with Database() as db:
            return db.buscar_tudo(query, (party_member_id,))

    @staticmethod
    def buscar_por_id(persona_id: int) -> sqlite3.Row | None:
        query = "SELECT * FROM persona WHERE id = ?"
        with Database() as db:
            return db.buscar_um(query, (persona_id,))