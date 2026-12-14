import os
import sqlite3
from types import TracebackType
from typing import Self

from dotenv import load_dotenv

load_dotenv()
DB_PATH = os.getenv("DATABASE", "data/persona.db")


def init_db(db_name: str = DB_PATH) -> None:
    diretorio = os.path.dirname(db_name)
    if diretorio:
        os.makedirs(diretorio, exist_ok=True)

    with sqlite3.connect(db_name) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        cursor = conn.cursor()

        cursor.executescript("""
        CREATE TABLE IF NOT EXISTS game (
            id TEXT PRIMARY KEY, -- 'p3r', 'p4g', 'p5r'
            titulo TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS trait (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            game_id TEXT NOT NULL,
            nome_en TEXT NOT NULL,
            nome_pt TEXT NOT NULL,
            descricao_en TEXT,
            descricao_pt TEXT,
            como_obter_en TEXT,
            como_obter_pt TEXT,
            FOREIGN KEY (game_id) REFERENCES game(id)
        );

        CREATE TABLE IF NOT EXISTS party_member (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            game_id TEXT NOT NULL,
            nome TEXT NOT NULL,
            tipo_arma_en TEXT NOT NULL,
            tipo_arma_pt TEXT NOT NULL,
            wild_card INTEGER NOT NULL DEFAULT 0,
            trait_id INTEGER,
            FOREIGN KEY (game_id) REFERENCES game(id),
            FOREIGN KEY (trait_id) REFERENCES trait(id) ON DELETE SET NULL
        );

        CREATE TABLE IF NOT EXISTS persona (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            party_member_id INTEGER NOT NULL,
            nome_en TEXT NOT NULL,
            nome_pt TEXT NOT NULL,
            arcana_en TEXT,
            arcana_pt TEXT,
            estagio INTEGER DEFAULT 1,
            trait_id INTEGER,
            FOREIGN KEY (party_member_id) REFERENCES party_member(id),
            FOREIGN KEY (trait_id) REFERENCES trait(id) ON DELETE SET NULL
        );

        CREATE TABLE IF NOT EXISTS skill (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            game_id TEXT NOT NULL, -- 'p3r', 'p4g', 'p5r'
            nome_en TEXT NOT NULL,
            nome_pt TEXT NOT NULL,
            descricao_en TEXT,
            descricao_pt TEXT,
            custo_en TEXT,
            custo_pt TEXT,
            elemento_en TEXT,
            elemento_pt TEXT,
            FOREIGN KEY (game_id) REFERENCES game(id)
        );

        CREATE TABLE IF NOT EXISTS persona_skill (
            persona_id INTEGER NOT NULL,
            skill_id INTEGER NOT NULL,
            como_obter_en TEXT,
            como_obter_pt TEXT,
            PRIMARY KEY (persona_id, skill_id),
            FOREIGN KEY (persona_id) REFERENCES persona(id) ON DELETE CASCADE,
            FOREIGN KEY (skill_id) REFERENCES skill(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS equipamento (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            game_id TEXT NOT NULL,
            categoria_en TEXT NOT NULL, -- 'weapon', 'ranged', 'armor', 'shoes', 'accessory'
            categoria_pt TEXT NOT NULL, -- 'arma', 'longo alcance', 'armadura', 'sapatos', 'acessório'
            nome_en TEXT NOT NULL,
            nome_pt TEXT NOT NULL,
            atributos_en TEXT,
            atributos_pt TEXT,
            como_obter_en TEXT,
            como_obter_pt TEXT,
            FOREIGN KEY (game_id) REFERENCES game(id)
        );

        CREATE TABLE IF NOT EXISTS party_member_equipamento (
            party_member_id INTEGER NOT NULL,
            equipamento_id INTEGER NOT NULL,
            nota_en TEXT,
            nota_pt TEXT,
            PRIMARY KEY (party_member_id, equipamento_id),
            FOREIGN KEY (party_member_id) REFERENCES party_member(id) ON DELETE CASCADE,
            FOREIGN KEY (equipamento_id) REFERENCES equipamento(id) ON DELETE CASCADE
        );
        """)
        conn.commit()


class Database:
    def __init__(self, db_name: str = DB_PATH) -> None:
        self.connection = sqlite3.connect(db_name)

        # Acessa colunas como dicionário no Python/Jinja (ex: row['nome_en'])
        self.connection.row_factory = sqlite3.Row

        self.connection.execute("PRAGMA foreign_keys = ON;")
        self.cursor = self.connection.cursor()

    def executar(self, query: str, params: tuple = ()) -> sqlite3.Cursor:
        self.cursor.execute(query, params)
        self.connection.commit()
        return self.cursor

    def buscar_tudo(self, query: str, params: tuple = ()) -> list[sqlite3.Row]:
        self.cursor.execute(query, params)
        return self.cursor.fetchall()

    def buscar_um(self, query: str, params: tuple = ()) -> sqlite3.Row | None:
        self.cursor.execute(query, params)
        return self.cursor.fetchone()

    def close(self) -> None:
        self.connection.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        if exc_type is not None:
            print(f"Erro no contexto: {exc_type.__name__} - {exc_value}")
        self.close()