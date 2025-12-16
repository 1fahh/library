import datetime

class Livro:
    def __init__(self, id_livro, titulo, autor, ano_publicacao, genero, status="Disponível",
                 historico="", data_devolucao=None):
        self.id_livro = id_livro
        self.titulo = titulo
        self.autor = autor
        self.ano_publicacao = ano_publicacao
        self.genero = genero
        self.status = status
        self.historico = historico
        self.data_devolucao = data_devolucao

    @classmethod
    def from_tuple(cls, tupla):
        """
        Cria uma instância de Livro a partir de uma tupla retornada pelo banco de dados

        Args:
            tupla (tuple): Dados do livro no formato (id, titulo, autor, ano, genero, status, historico, data_devolucao)

        Returns:
            Livro: Instância da classe Livro
        """
        id_livro, titulo, autor, ano, genero, status, historico, data_devolucao = tupla
        return cls(id_livro, titulo, autor, ano, genero, status, historico, data_devolucao)

    def exibir_formatado(self):
        """Exibe as informações do livro formatadas"""
        print("\n" + "=" * 50)
        print(f"LIVRO: {self.titulo}")
        print("=" * 50)
        print(f"ID: {self.id_livro}")
        print(f"Autor: {self.autor}")
        print(f"Ano de Publicação: {self.ano_publicacao}")
        print(f"Gênero: {self.genero}")
        print(f"Status: {self.status}")

        if self.data_devolucao and self.status == "Alugado":
            print(
                f"Data de Devolução: {self.data_devolucao.strftime('%d/%m/%Y') if isinstance(self.data_devolucao, datetime.date) else self.data_devolucao}")

        if self.historico:
            print("\nHistórico:")
            print(self.historico)

        print("=" * 50 + "\n")