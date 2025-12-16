
import time
from typing import Any, List, Optional

from colorama import Fore, Style

from database.db_connection import DatabaseConnection
from models.livro import Livro

class LivroService:
    def __init__(self, db_connection: DatabaseConnection, constants=None):
        self.db: DatabaseConnection = db_connection
        self.constants = constants  # Pode ser BibliotecaConstants ou similar

    def adicionar_livro(
        self,
        id_livro: str,
        titulo: str,
        autor: str,
        ano_publicacao: int,
        genero: str = "",
    ) -> bool:
        try:
            query = """
                INSERT INTO livros (id_livro, titulo, autor, ano_publicacao, genero, status, historico)
                VALUES (%s, %s, %s, %s, %s, %s, '')
            """
            valores = (
                id_livro,
                titulo,
                autor,
                ano_publicacao,
                genero,
                self.constants.STATUS_DISPONIVEL if self.constants else "Disponível",
            )
            return self.db.execute_query(query, valores, commit=True)
        except Exception as e:
            print(Fore.RED + f"❌ Erro ao adicionar livro: {str(e)}" + Style.RESET_ALL)
            time.sleep(2)
            return False

    def consultar_por_id(self, id_livro: str) -> Optional[Livro]:
        try:
            query = "SELECT * FROM livros WHERE id_livro = %s"
            self.db.execute_query(query, (id_livro,))
            resultado = self.db.fetch_one()
            if resultado:
                return Livro.from_tuple(resultado)
            return None
        except Exception as e:
            print(Fore.RED + f"❌ Erro ao consultar livro: {str(e)}" + Style.RESET_ALL)
            time.sleep(2)
            return None

    def consultar_por_titulo(self, titulo: str) -> List[Livro]:
        try:
            self.db.execute_query(
                "SELECT * FROM livros WHERE titulo LIKE %s", (f"%{titulo}%",)
            )
            resultados = self.db.fetch_all()
            return [Livro.from_tuple(row) for row in resultados] if resultados else []
        except Exception as e:
            print(
                Fore.RED
                + f"❌ Erro ao consultar por título: {str(e)}"
                + Style.RESET_ALL
            )
            time.sleep(2)
            return []

    def atualizar_livro(self, id_livro: str, campo: str, novo_valor: Any) -> bool:
        try:
            campos_validos = ["titulo", "autor", "ano_publicacao", "genero"]
            if campo not in campos_validos:
                print(Fore.RED + f"❌ Campo inválido: {campo}" + Style.RESET_ALL)
                time.sleep(2)
                return False
            query = f"UPDATE livros SET {campo} = %s WHERE id_livro = %s"
            return self.db.execute_query(query, (novo_valor, id_livro), commit=True)
        except Exception as e:
            print(Fore.RED + f"❌ Erro ao atualizar livro: {str(e)}" + Style.RESET_ALL)
            time.sleep(2)
            return False

    def remover_livro(self, id_livro: str) -> bool:
        try:
            query = "DELETE FROM livros WHERE id_livro = %s"
            return self.db.execute_query(query, (id_livro,), commit=True)
        except Exception as e:
            print(Fore.RED + f"❌ Erro ao remover livro: {str(e)}" + Style.RESET_ALL)
            time.sleep(2)
            return False
