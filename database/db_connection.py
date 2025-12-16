from typing import Any, Optional
import mysql.connector


class DatabaseConnection:
    def __init__(self, host: str, port: int, user: str, password: str, database: str):
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.database = database
        self.conexao: Optional[Any] = None
        self.cursor: Optional[Any] = None
        self.connect()

    def connect(self) -> bool:
        """Estabelece conexão com o banco de dados"""
        try:
            # Tenta conectar ao banco de dados
            self.conexao = mysql.connector.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database,
            )
            self.cursor = self.conexao.cursor()
            print("Conexão com o banco de dados estabelecida com sucesso!")
            return True
        except mysql.connector.Error as err:
            print(f"Erro na conexão com o banco de dados: {err}")
            return False

    def create_database_if_not_exists(self) -> bool:
        """Cria o banco de dados se não existir"""
        try:
            # Tentar conectar sem especificar banco de dados
            conexao_sem_db = mysql.connector.connect(
                host=self.host, port=self.port, user=self.user, password=self.password
            )
            cursor_sem_db = conexao_sem_db.cursor()

            # Criar banco de dados
            cursor_sem_db.execute(f"CREATE DATABASE IF NOT EXISTS {self.database}")
            conexao_sem_db.close()
            print(f"Banco de dados '{self.database}' criado com sucesso!")
            return True
        except mysql.connector.Error as err:
            print(f"Falha ao criar banco de dados: {err}")
            return False

    def execute_query(
        self, query: str, params: Optional[tuple] = None, commit: bool = False
    ) -> bool:
        """Executa uma query SQL com parâmetros opcionais"""
        try:
            if not self.is_connected():
                self.connect()

            if self.cursor is None:
                return False

            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)

            if commit and self.conexao is not None:
                self.conexao.commit()

            return True
        except mysql.connector.Error as err:
            print(f"Erro ao executar query: {err}")
            return False

    def fetch_one(self) -> Optional[tuple]:
        """Retorna apenas um resultado da consulta"""
        if self.cursor is None:
            return None
        return self.cursor.fetchone()

    def fetch_all(self) -> list:
        """Retorna todos os resultados da consulta"""
        if self.cursor is None:
            return []
        return self.cursor.fetchall()

    def is_connected(self) -> bool:
        """Verifica se a conexão está ativa"""
        return self.conexao is not None and self.conexao.is_connected()

    def close(self) -> None:
        """Fecha a conexão com o banco de dados"""
        if self.is_connected():
            if self.cursor is not None:
                self.cursor.close()
            if self.conexao is not None:
                self.conexao.close()
            print("Conexão com o banco de dados encerrada.")
