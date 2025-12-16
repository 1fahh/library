import datetime
import time
from difflib import get_close_matches
from typing import Any, List, Optional

import questionary
from colorama import Fore, Style, init

from models.livro import Livro
from database.db_connection import DatabaseConnection

from services.livro_service import LivroService
from services.emprestimo_service import EmprestimoService
from services.relatorio_service import RelatorioService

init(autoreset=True)

class BibliotecaConstants:
    STATUS_DISPONIVEL = "Disponível"
    STATUS_ALUGADO = "Alugado"

    ERRO_ID_VAZIO = "ID não pode ser vazio"
    ERRO_TITULO_VAZIO = "Título não pode ser vazio"
    ERRO_AUTOR_VAZIO = "Autor não pode ser vazio"
    ERRO_ANO_INVALIDO = "Ano inválido"
    ERRO_DIAS_INVALIDOS = "Dias devem ser numéricos e positivos"
    ERRO_CAMPO_INVALIDO = "Campo inválido"
    ERRO_LIVRO_JA_EXISTE = "Livro com ID {id_livro} já existe!"
    ERRO_LIVRO_NAO_EXISTE = "Livro com ID {id_livro} não existe!"
    ERRO_LIVRO_JA_ALUGADO = "Livro '{titulo}' já está alugado!"
    ERRO_LIVRO_JA_DISPONIVEL = "Livro '{titulo}' já está disponível (não alugado)!"

    SUCESSO_LIVRO_CADASTRADO = "Livro '{titulo}' cadastrado com sucesso!"
    SUCESSO_LIVRO_REMOVIDO = "Livro '{titulo}' removido com sucesso!"
    SUCESSO_LIVRO_ATUALIZADO = "Livro atualizado com sucesso! {campo}: {valor}"
    SUCESSO_LIVRO_ALUGADO = "Livro '{titulo}' alugado com sucesso para {cliente}!"
    SUCESSO_LIVRO_DEVOLVIDO = "Livro '{titulo}' devolvido com sucesso!"

    FORMATO_DATA = "%d/%m/%Y"
    FORMATO_DATA_HORA = "%d/%m/%Y %H:%M"

    LARGURA_ID = 15
    LARGURA_TITULO = 30
    LARGURA_AUTOR = 20
    LARGURA_ANO = 6
    LARGURA_GENERO = 15
    LARGURA_STATUS = 30

class BibliotecaService:
    def __init__(self, db_connection: DatabaseConnection) -> None:
        self.db: DatabaseConnection = db_connection
        self.constants: BibliotecaConstants = BibliotecaConstants()
        self.livro_service: LivroService = LivroService(self.db, self.constants)
        self.emprestimo_service: EmprestimoService = EmprestimoService(
            self.db, self.constants
        )
        self.relatorio_service: RelatorioService = RelatorioService(
            self.db, self.constants
        )
        self.criar_tabela()

    def criar_tabela(self) -> None:
        query = """
                CREATE TABLE IF NOT EXISTS livros (
                    id_livro VARCHAR(20) PRIMARY KEY,
                    titulo VARCHAR(100) NOT NULL,
                    autor VARCHAR(100) NOT NULL,
                    ano_publicacao INT,
                    genero VARCHAR(50),
                    status VARCHAR(20) DEFAULT 'Disponível',
                    historico TEXT,
                    data_devolucao DATE
                )
                """
        if self.db.execute_query(query, commit=True):
            print(
                Fore.GREEN
                + "✓ Tabela de livros verificada/criada com sucesso."
                + Style.RESET_ALL
            )

    def menu_principal(self) -> None:
        while True:
            print(Fore.CYAN + "\n" + "═" * 60)
            print(Fore.CYAN + "🌟 SISTEMA DE GERENCIAMENTO DE BIBLIOTECA 🌟".center(60))
            print(Fore.CYAN + "═" * 60 + Style.RESET_ALL)

            acao = questionary.select(
                "O que deseja fazer?",
                choices=[
                    "Adicionar livro",
                    "Consultar por ID",
                    "Consultar por título",
                    "Atualizar livro",
                    "Remover livro",
                    "Alugar livro",
                    "Devolver livro",
                    "Ver relatório",
                    "Sair",
                ],
                style=questionary.Style(
                    [
                        ("qmark", "fg:#00aa00 bold"),
                        ("question", "fg:#00aa00 bold"),
                        ("answer", "fg:#ffffff"),
                        ("pointer", "fg:#ff00ff bold"),
                        ("selected", "fg:#ffffff bg:#444444"),
                    ]
                ),
            ).ask()

            if acao == "Sair":
                print(Fore.CYAN + "\n🔹 Saindo do sistema. Até logo!" + Style.RESET_ALL)
                break
            elif acao == "Adicionar livro":
                self.adicionar_livro_interativo()
            elif acao == "Consultar por ID":
                self.consultar_por_id_interativo()
            elif acao == "Consultar por título":
                self.consultar_por_titulo_interativo()
            elif acao == "Atualizar livro":
                self.atualizar_livro_interativo()
            elif acao == "Remover livro":
                self.remover_livro_interativo()
            elif acao == "Alugar livro":
                self.alugar_livro_interativo()
            elif acao == "Devolver livro":
                self.devolver_livro_interativo()
            elif acao == "Ver relatório":
                self.relatorio_livros()

    def adicionar_livro_interativo(self) -> None:
        print(Fore.MAGENTA + "\n" + "─" * 60)
        print(Fore.MAGENTA + "📚 ADICIONAR NOVO LIVRO 📚".center(60))
        print(Fore.MAGENTA + "─" * 60 + Style.RESET_ALL)

        id_livro = questionary.text(
            "Digite o ID do livro:",
            validate=lambda x: x.strip() != "" or self.constants.ERRO_ID_VAZIO,
        ).ask()

        self.db.execute_query(
            "SELECT id_livro FROM livros WHERE id_livro = %s", (id_livro,)
        )
        if self.db.fetch_one():
            print(
                Fore.RED
                + f"❌ Erro: {self.constants.ERRO_LIVRO_JA_EXISTE.format(id_livro=id_livro)}"
                + Style.RESET_ALL
            )
            time.sleep(2)  # Pausa para ver erro
            return

        titulo = questionary.text(
            "Digite o título do livro:",
            validate=lambda x: x.strip() != "" or self.constants.ERRO_TITULO_VAZIO,
        ).ask()
        autor = questionary.text(
            "Digite o autor do livro:",
            validate=lambda x: x.strip() != "" or self.constants.ERRO_AUTOR_VAZIO,
        ).ask()
        ano = questionary.text(
            "Digite o ano de publicação:",
            validate=lambda x: x.isdigit()
            and 0 < int(x) <= datetime.date.today().year
            or self.constants.ERRO_ANO_INVALIDO,
        ).ask()
        genero = questionary.text("Digite o gênero do livro (opcional):").ask() or None

        if self.adicionar_livro(id_livro, titulo, autor, int(ano), genero):
            print(
                Fore.GREEN
                + f"✅ {self.constants.SUCESSO_LIVRO_CADASTRADO.format(titulo=titulo)}"
                + Style.RESET_ALL
            )
            print(Fore.YELLOW + "\n📖 Detalhes do Livro Cadastrado:" + Style.RESET_ALL)
            print(Fore.CYAN + "═" * 50)
            print(f"{Fore.WHITE}ID: {id_livro}")
            print(f"{Fore.WHITE}Título: {titulo}")
            print(f"{Fore.WHITE}Autor: {autor}")
            print(f"{Fore.WHITE}Ano: {ano}")
            print(f"{Fore.WHITE}Gênero: {genero or 'Não especificado'}")
            print(f"{Fore.WHITE}Status: {self.constants.STATUS_DISPONIVEL}")
            print(Fore.CYAN + "═" * 50 + Style.RESET_ALL)

            # MELHORADO: Pausa para leitura dos detalhes
            print(
                Fore.YELLOW
                + "\n⏳ Livro adicionado! Visualize os detalhes acima."
                + Style.RESET_ALL
            )
            time.sleep(3)  # 3 segundos para ler os detalhes

            print(Fore.YELLOW + "Salvando no banco de dados", end="")
            for _ in range(3):
                time.sleep(0.8)  # Animação mais lenta
                print(".", end="", flush=True)
            print(" ✅" + Style.RESET_ALL)
            time.sleep(1)

    def adicionar_livro(
        self,
        id_livro: str,
        titulo: str,
        autor: str,
        ano_publicacao: int,
        genero: Optional[str],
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
                self.constants.STATUS_DISPONIVEL,
            )
            return self.db.execute_query(query, valores, commit=True)
        except Exception as e:
            print(Fore.RED + f"❌ Erro ao adicionar livro: {str(e)}" + Style.RESET_ALL)
            time.sleep(2)
            return False

    def remover_livro_interativo(self) -> None:
        print(Fore.MAGENTA + "\n" + "─" * 60)
        print(Fore.MAGENTA + "🗑️ REMOVER LIVRO 🗑️".center(60))
        print(Fore.MAGENTA + "─" * 60 + Style.RESET_ALL)

        id_livro = questionary.text(
            "Digite o ID do livro a remover:",
            validate=lambda x: x.strip() != "" or self.constants.ERRO_ID_VAZIO,
        ).ask()

        self.db.execute_query(
            "SELECT id_livro, titulo FROM livros WHERE id_livro = %s", (id_livro,)
        )
        livro = self.db.fetch_one()

        if not livro:
            print(
                Fore.RED
                + f"❌ Erro: {self.constants.ERRO_LIVRO_NAO_EXISTE.format(id_livro=id_livro)}"
                + Style.RESET_ALL
            )
            time.sleep(2)
            return

        titulo_livro = livro[1]
        confirmacao = questionary.confirm(
            f"⚠️ Tem certeza que deseja remover o livro '{titulo_livro}' (ID: {id_livro})?"
        ).ask()

        if not confirmacao:
            print(Fore.CYAN + "ℹ️ Operação cancelada." + Style.RESET_ALL)
            time.sleep(1.5)
            return

        query = "DELETE FROM livros WHERE id_livro = %s"
        if self.db.execute_query(query, (id_livro,), commit=True):
            print(
                Fore.GREEN
                + f"✅ {self.constants.SUCESSO_LIVRO_REMOVIDO.format(titulo=titulo_livro)}"
                + Style.RESET_ALL
            )

            # ADICIONADO: Animação de remoção
            print(Fore.YELLOW + "Removendo do banco de dados", end="")
            for _ in range(3):
                time.sleep(0.7)
                print(".", end="", flush=True)
            print(" ✅" + Style.RESET_ALL)
            time.sleep(1.5)
        else:
            print(Fore.RED + "❌ Erro ao remover o livro." + Style.RESET_ALL)
            time.sleep(2)

    def consultar_por_id_interativo(self) -> None:
        print(Fore.MAGENTA + "\n" + "─" * 60)
        print(Fore.MAGENTA + "🔍 CONSULTAR LIVRO POR ID 🔍".center(60))
        print(Fore.MAGENTA + "─" * 60 + Style.RESET_ALL)

        id_livro = questionary.text(
            "Digite o ID do livro:",
            validate=lambda x: x.strip() != "" or self.constants.ERRO_ID_VAZIO,
        ).ask()
        livro = self.consultar_por_id(id_livro)

        if not livro:
            print(
                Fore.RED
                + f"❌ Livro com ID {id_livro} não encontrado."
                + Style.RESET_ALL
            )
            time.sleep(2)

    def consultar_por_titulo_interativo(self) -> None:
        print(Fore.MAGENTA + "\n" + "─" * 60)
        print(Fore.MAGENTA + "🔎 CONSULTAR LIVRO POR TÍTULO 🔎".center(60))
        print(Fore.MAGENTA + "─" * 60 + Style.RESET_ALL)

        titulo = questionary.text(
            "Digite o título (ou parte dele) para busca:",
            validate=lambda x: x.strip() != "" or self.constants.ERRO_TITULO_VAZIO,
        ).ask()
        resultados = self.consultar_por_titulo(titulo)

        if resultados:
            if len(resultados) > 1:
                print(
                    Fore.CYAN
                    + f"\nℹ️ {len(resultados)} livros encontrados. Selecione um para ver detalhes:"
                    + Style.RESET_ALL
                )
                time.sleep(1)
                escolhas = [
                    f"{livro.titulo} (ID: {livro.id_livro})" for livro in resultados
                ]
                acao = questionary.select(
                    "Selecione um livro ou volte:",
                    choices=escolhas + ["Voltar"],
                    style=questionary.Style(
                        [
                            ("qmark", "fg:#00aa00 bold"),
                            ("question", "fg:#00aa00 bold"),
                            ("answer", "fg:#ffffff"),
                            ("pointer", "fg:#ff00ff bold"),
                            ("selected", "fg:#ffffff bg:#444444"),
                        ]
                    ),
                ).ask()

                if acao != "Voltar":
                    id_selecionado = acao.split("(ID: ")[1][:-1]
                    self.consultar_por_id(id_selecionado)
        else:
            print(
                Fore.CYAN
                + f"ℹ️ Nenhum livro encontrado com título semelhante a '{titulo}'."
                + Style.RESET_ALL
            )
            time.sleep(2)

    def atualizar_livro_interativo(self) -> None:
        print(Fore.MAGENTA + "\n" + "─" * 60)
        print(Fore.MAGENTA + "✏️ ATUALIZAR LIVRO ✏️".center(60))
        print(Fore.MAGENTA + "─" * 60 + Style.RESET_ALL)

        id_livro = questionary.text(
            "Digite o ID do livro a atualizar:",
            validate=lambda x: x.strip() != "" or self.constants.ERRO_ID_VAZIO,
        ).ask()

        self.db.execute_query(
            "SELECT id_livro FROM livros WHERE id_livro = %s", (id_livro,)
        )
        if not self.db.fetch_one():
            print(
                Fore.RED
                + f"❌ Erro: {self.constants.ERRO_LIVRO_NAO_EXISTE.format(id_livro=id_livro)}"
                + Style.RESET_ALL
            )
            time.sleep(2)
            return

        campo = questionary.select(
            "Qual campo deseja atualizar?",
            choices=["Título", "Autor", "Ano de Publicação", "Gênero"],
            style=questionary.Style(
                [
                    ("qmark", "fg:#00aa00 bold"),
                    ("question", "fg:#00aa00 bold"),
                    ("answer", "fg:#ffffff"),
                    ("pointer", "fg:#ff00ff bold"),
                    ("selected", "fg:#ffffff bg:#444444"),
                ]
            ),
        ).ask()

        # Mapeamento correto dos campos para o banco de dados
        mapeamento_campos = {
            "Título": "titulo",
            "Autor": "autor",
            "Ano de Publicação": "ano_publicacao",
            "Gênero": "genero",
        }

        campo_db = mapeamento_campos[campo]

        novo_valor = questionary.text(
            f"Digite o novo valor para {campo}:",
            validate=lambda x: x.strip() != ""
            or f"Valor para {campo} não pode ser vazio",
        ).ask()

        if campo_db == "ano_publicacao":
            if not novo_valor.isdigit() or not (
                0 < int(novo_valor) <= datetime.date.today().year
            ):
                print(
                    Fore.RED
                    + f"❌ Erro: {self.constants.ERRO_ANO_INVALIDO}"
                    + Style.RESET_ALL
                )
                time.sleep(2)
                return
            novo_valor = int(novo_valor)

        if self.atualizar_livro(id_livro, campo_db, novo_valor):
            print(
                Fore.GREEN
                + f"✅ {self.constants.SUCESSO_LIVRO_ATUALIZADO.format(campo=campo, valor=novo_valor)}"
                + Style.RESET_ALL
            )

            # ADICIONADO: Mostra o livro atualizado
            print(Fore.CYAN + "\n📖 Verificando alterações..." + Style.RESET_ALL)
            time.sleep(1)
            self.consultar_por_id(id_livro)  # Mostra o livro atualizado
        else:
            print(
                Fore.RED
                + f"❌ Erro ao atualizar o campo {campo} do livro."
                + Style.RESET_ALL
            )
            time.sleep(2)

    def alugar_livro_interativo(self) -> None:
        print(Fore.MAGENTA + "\n" + "─" * 60)
        print(Fore.MAGENTA + "📕 ALUGAR LIVRO 📕".center(60))
        print(Fore.MAGENTA + "─" * 60 + Style.RESET_ALL)

        id_livro = questionary.text(
            "Digite o ID do livro a alugar:",
            validate=lambda x: x.strip() != "" or self.constants.ERRO_ID_VAZIO,
        ).ask()

        self.db.execute_query(
            "SELECT status, titulo FROM livros WHERE id_livro = %s", (id_livro,)
        )
        resultado = self.db.fetch_one()

        if not resultado:
            print(
                Fore.RED
                + f"❌ Erro: {self.constants.ERRO_LIVRO_NAO_EXISTE.format(id_livro=id_livro)}"
                + Style.RESET_ALL
            )
            time.sleep(2)
            return

        status, titulo = resultado
        if status == self.constants.STATUS_ALUGADO:
            print(
                Fore.RED
                + f"❌ Erro: {self.constants.ERRO_LIVRO_JA_ALUGADO.format(titulo=titulo)}"
                + Style.RESET_ALL
            )
            time.sleep(2)
            return

        nome_cliente = questionary.text(
            "Digite o nome do cliente:",
            validate=lambda x: x.strip() != "" or "Nome do cliente não pode ser vazio",
        ).ask()
        dias_emprestimo = questionary.text(
            "Digite a quantidade de dias para o empréstimo (padrão: 14):",
            default="14",
            validate=lambda x: x.isdigit()
            and int(x) > 0
            or self.constants.ERRO_DIAS_INVALIDOS,
        ).ask()

        self.alugar_livro(id_livro, nome_cliente, int(dias_emprestimo))

    def devolver_livro_interativo(self) -> None:
        print(Fore.MAGENTA + "\n" + "─" * 60)
        print(Fore.MAGENTA + "📗 DEVOLVER LIVRO 📗".center(60))
        print(Fore.MAGENTA + "─" * 60 + Style.RESET_ALL)

        id_livro = questionary.text(
            "Digite o ID do livro a devolver:",
            validate=lambda x: x.strip() != "" or self.constants.ERRO_ID_VAZIO,
        ).ask()
        self.devolver_livro(id_livro)

    def consultar_por_id(self, id_livro: str) -> Optional[Livro]:
        try:
            query = "SELECT * FROM livros WHERE id_livro = %s"
            self.db.execute_query(query, (id_livro,))
            resultado = self.db.fetch_one()

            if resultado:
                livro = Livro.from_tuple(resultado)
                print(Fore.CYAN + "\n" + "═" * 60)
                print(Fore.CYAN + "📖 DETALHES DO LIVRO 📖".center(60))
                print(Fore.CYAN + "═" * 60 + Style.RESET_ALL)
                livro.exibir_formatado()
                print(Fore.CYAN + "═" * 60 + Style.RESET_ALL)

                # ADICIONADO: Pausa para leitura
                print(
                    Fore.YELLOW
                    + "\n⏳ Aguarde um momento para visualizar..."
                    + Style.RESET_ALL
                )
                time.sleep(3)  # 3 segundos para ler

                input(
                    Fore.CYAN + "\nPressione Enter para continuar..." + Style.RESET_ALL
                )
                return livro
            else:
                print(
                    Fore.RED
                    + f"❌ Livro com ID {id_livro} não encontrado."
                    + Style.RESET_ALL
                )
                time.sleep(2)
            return None
        except Exception as e:
            print(Fore.RED + f"❌ Erro ao consultar livro: {str(e)}" + Style.RESET_ALL)
            time.sleep(2)
            return None

    def consultar_por_titulo(self, titulo: str) -> List[Livro]:
        try:
            self.db.execute_query("SELECT id_livro, titulo FROM livros")
            todos_livros = self.db.fetch_all()

            if not todos_livros:
                print(
                    Fore.YELLOW
                    + "❓ Nenhum livro cadastrado no sistema."
                    + Style.RESET_ALL
                )
                time.sleep(2)
                return []

            # Create a dictionary to map titles to their book IDs
            titulo_para_ids = {}
            for livro_id, livro_titulo in todos_livros:
                if livro_titulo:
                    if livro_titulo not in titulo_para_ids:
                        titulo_para_ids[livro_titulo] = []
                    titulo_para_ids[livro_titulo].append(livro_id)

            titulos = list(titulo_para_ids.keys())
            matches = get_close_matches(titulo, titulos, n=5, cutoff=0.6)

            resultados = []
            seen_ids = set()

            if matches:
                print(
                    Fore.CYAN
                    + f"\nℹ️ Resultados da pesquisa para '{titulo}':"
                    + Style.RESET_ALL
                )
                print(Fore.CYAN + "─" * 60 + Style.RESET_ALL)

                for match in matches:
                    # Get all book IDs for this matching title
                    ids_for_match = titulo_para_ids[match]

                    for id_match in ids_for_match:
                        if id_match not in seen_ids:
                            self.db.execute_query(
                                "SELECT * FROM livros WHERE id_livro = %s", (id_match,)
                            )
                            info_livro = self.db.fetch_one()
                            if info_livro:
                                livro_obj = Livro.from_tuple(info_livro)
                                resultados.append(livro_obj)
                                seen_ids.add(id_match)
                                livro_obj.exibir_formatado()
                                print(Fore.CYAN + "─" * 60 + Style.RESET_ALL)

                                # ADICIONADO: Pausa entre cada livro
                                time.sleep(1.5)  # 1.5 segundos entre livros

                # ADICIONADO: Pausa final para ver todos os resultados
                print(
                    Fore.YELLOW
                    + f"\n⏳ Exibindo {len(resultados)} resultado(s). Aguarde um momento..."
                    + Style.RESET_ALL
                )
                time.sleep(2)
                input(
                    Fore.CYAN + "\nPressione Enter para continuar..." + Style.RESET_ALL
                )

            return resultados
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
            # Mapeamento dos campos válidos (já convertidos na função interativa)
            campos_validos = ["titulo", "autor", "ano_publicacao", "genero"]

            # O campo já vem convertido da função interativa, então só validamos
            if campo not in campos_validos:
                print(
                    Fore.RED
                    + f"❌ {self.constants.ERRO_CAMPO_INVALIDO}. Campos válidos: {', '.join(campos_validos)}"
                    + Style.RESET_ALL
                )
                time.sleep(2)
                return False

            query = f"UPDATE livros SET {campo} = %s WHERE id_livro = %s"
            return self.db.execute_query(query, (novo_valor, id_livro), commit=True)
        except Exception as e:
            print(Fore.RED + f"❌ Erro ao atualizar livro: {str(e)}" + Style.RESET_ALL)
            time.sleep(2)
            return False

    def alugar_livro(
        self, id_livro: str, nome_cliente: str, dias_emprestimo: int = 14
    ) -> bool:
        try:
            self.db.execute_query(
                "SELECT status, titulo, historico FROM livros WHERE id_livro = %s",
                (id_livro,),
            )
            resultado = self.db.fetch_one()

            if not resultado:
                print(
                    Fore.RED
                    + f"❌ Erro: {self.constants.ERRO_LIVRO_NAO_EXISTE.format(id_livro=id_livro)}"
                    + Style.RESET_ALL
                )
                time.sleep(2)
                return False

            status, titulo, historico = resultado
            if status == self.constants.STATUS_ALUGADO:
                print(
                    Fore.RED
                    + f"❌ Erro: {self.constants.ERRO_LIVRO_JA_ALUGADO.format(titulo=titulo)}"
                    + Style.RESET_ALL
                )
                time.sleep(2)
                return False

            data_atual = datetime.date.today()
            data_devolucao = data_atual + datetime.timedelta(days=dias_emprestimo)

            data_hora_atual = datetime.datetime.now().strftime(
                self.constants.FORMATO_DATA_HORA
            )
            data_dev_formatada = data_devolucao.strftime(self.constants.FORMATO_DATA)

            nova_entrada = (
                f"{data_hora_atual} - Alugado para {nome_cliente}. "
                f"Devolução prevista: {data_dev_formatada}\n"
            )
            historico_atualizado = nova_entrada + (historico if historico else "")

            query = """
                    UPDATE livros
                    SET status         = %s,
                        historico      = %s,
                        data_devolucao = %s
                    WHERE id_livro = %s
                    """
            if self.db.execute_query(
                query,
                (
                    self.constants.STATUS_ALUGADO,
                    historico_atualizado,
                    data_devolucao,
                    id_livro,
                ),
                commit=True,
            ):
                print(
                    Fore.GREEN
                    + f"✅ {self.constants.SUCESSO_LIVRO_ALUGADO.format(titulo=titulo, cliente=nome_cliente)}"
                    + Style.RESET_ALL
                )
                print(
                    Fore.YELLOW
                    + f"📆 Data de devolução: {data_dev_formatada}"
                    + Style.RESET_ALL
                )

                # ADICIONADO: Mostra resumo do empréstimo
                print(Fore.CYAN + "\n📋 RESUMO DO EMPRÉSTIMO:")
                print(Fore.CYAN + "═" * 40)
                print(f"{Fore.WHITE}Livro: {titulo}")
                print(f"{Fore.WHITE}Cliente: {nome_cliente}")
                print(
                    f"{Fore.WHITE}Data do empréstimo: {data_atual.strftime('%d/%m/%Y')}"
                )
                print(f"{Fore.WHITE}Data de devolução: {data_dev_formatada}")
                print(f"{Fore.WHITE}Dias de empréstimo: {dias_emprestimo}")
                print(Fore.CYAN + "═" * 40 + Style.RESET_ALL)

                time.sleep(3)  # 3 segundos para ler o resumo
                input(
                    Fore.CYAN + "\nPressione Enter para continuar..." + Style.RESET_ALL
                )
                return True
            return False
        except Exception as e:
            print(Fore.RED + f"❌ Erro ao alugar livro: {str(e)}" + Style.RESET_ALL)
            time.sleep(2)
            return False

    def devolver_livro(self, id_livro: str) -> bool:
        try:
            self.db.execute_query(
                "SELECT status, titulo, historico, data_devolucao FROM livros WHERE id_livro = %s",
                (id_livro,),
            )
            resultado = self.db.fetch_one()

            if not resultado:
                print(
                    Fore.RED
                    + f"❌ Erro: {self.constants.ERRO_LIVRO_NAO_EXISTE.format(id_livro=id_livro)}"
                    + Style.RESET_ALL
                )
                time.sleep(2)
                return False

            status, titulo, historico, data_devolucao = resultado
            if status == self.constants.STATUS_DISPONIVEL:
                print(
                    Fore.RED
                    + f"❌ Erro: {self.constants.ERRO_LIVRO_JA_DISPONIVEL.format(titulo=titulo)}"
                    + Style.RESET_ALL
                )
                time.sleep(2)
                return False

            hoje = datetime.date.today()
            if data_devolucao and hoje > data_devolucao:
                dias_atraso = (hoje - data_devolucao).days
                print(
                    Fore.YELLOW
                    + f"⚠️ Atenção: Livro devolvido com {dias_atraso} dias de atraso!"
                    + Style.RESET_ALL
                )

            data_hora_atual = datetime.datetime.now().strftime(
                self.constants.FORMATO_DATA_HORA
            )
            nova_entrada = f"{data_hora_atual} - Livro devolvido.\n"
            historico_atualizado = nova_entrada + (historico if historico else "")

            query = """
                    UPDATE livros
                    SET status         = %s,
                        historico      = %s,
                        data_devolucao = NULL
                    WHERE id_livro = %s
                    """
            if self.db.execute_query(
                query,
                (self.constants.STATUS_DISPONIVEL, historico_atualizado, id_livro),
                commit=True,
            ):
                print(
                    Fore.GREEN
                    + f"✅ {self.constants.SUCESSO_LIVRO_DEVOLVIDO.format(titulo=titulo)}"
                    + Style.RESET_ALL
                )

                # ADICIONADO: Mostra resumo da devolução
                print(Fore.CYAN + "\n📋 RESUMO DA DEVOLUÇÃO:")
                print(Fore.CYAN + "═" * 40)
                print(f"{Fore.WHITE}Livro: {titulo}")
                print(f"{Fore.WHITE}Data da devolução: {hoje.strftime('%d/%m/%Y')}")
                if data_devolucao and hoje > data_devolucao:
                    dias_atraso = (hoje - data_devolucao).days
                    print(f"{Fore.RED}⚠️ Atraso: {dias_atraso} dias")
                else:
                    print(f"{Fore.GREEN}✅ Devolução no prazo")
                print(Fore.CYAN + "═" * 40 + Style.RESET_ALL)

                time.sleep(3)  # 3 segundos para ler o resumo
                input(
                    Fore.CYAN + "\nPressione Enter para continuar..." + Style.RESET_ALL
                )
                return True
            return False
        except Exception as e:
            print(Fore.RED + f"❌ Erro ao devolver livro: {str(e)}" + Style.RESET_ALL)
            time.sleep(2)
            return False

    def relatorio_livros(self) -> None:
        try:
            print(Fore.CYAN + "\n" + "═" * 80)
            print(Fore.CYAN + "📊 RELATÓRIO DE LIVROS 📊".center(80))
            print(Fore.CYAN + "═" * 80 + Style.RESET_ALL)

            filtro = questionary.select(
                "Filtrar por status?",
                choices=[
                    "Todos",
                    self.constants.STATUS_DISPONIVEL,
                    self.constants.STATUS_ALUGADO,
                ],
                style=questionary.Style(
                    [
                        ("qmark", "fg:#00aa00 bold"),
                        ("question", "fg:#00aa00 bold"),
                        ("answer", "fg:#ffffff"),
                        ("pointer", "fg:#ff00ff bold"),
                        ("selected", "fg:#ffffff bg:#444444"),
                    ]
                ),
            ).ask()

            query = "SELECT * FROM livros"
            if filtro != "Todos":
                query += f" WHERE status = '{filtro}'"
            query += " ORDER BY titulo"

            self.db.execute_query(query)
            livros = self.db.fetch_all()

            if not livros:
                if filtro == self.constants.STATUS_ALUGADO:
                    print(
                        Fore.CYAN
                        + "ℹ️ Não há livros alugados no sistema."
                        + Style.RESET_ALL
                    )
                    time.sleep(2)
                    return
                else:
                    print(
                        Fore.YELLOW
                        + "📚 Não há livros cadastrados no sistema."
                        + Style.RESET_ALL
                    )
                    print(
                        Fore.CYAN
                        + "💡 Que tal começar adicionando alguns livros?"
                        + Style.RESET_ALL
                    )

                    # Oferece opção de adicionar livro
                    adicionar = questionary.confirm(
                        "Deseja adicionar um livro agora?", default=True
                    ).ask()

                    if adicionar:
                        print(
                            Fore.GREEN
                            + "✨ Redirecionando para adicionar livro..."
                            + Style.RESET_ALL
                        )
                        time.sleep(1)
                        self.adicionar_livro_interativo()
                    else:
                        print(
                            Fore.CYAN
                            + "👍 Voltando ao menu principal..."
                            + Style.RESET_ALL
                        )
                        time.sleep(1)
                    return

            c = self.constants
            largura_total = (
                c.LARGURA_ID
                + c.LARGURA_TITULO
                + c.LARGURA_AUTOR
                + c.LARGURA_ANO
                + c.LARGURA_GENERO
                + c.LARGURA_STATUS
                + 5
            )

            print(Fore.CYAN + "\n" + "═" * largura_total)
            print(
                Fore.CYAN
                + f"{'ID':<{c.LARGURA_ID}} | {'Título':<{c.LARGURA_TITULO}} | {'Autor':<{c.LARGURA_AUTOR}} | "
                + f"{'Ano':<{c.LARGURA_ANO}} | {'Gênero':<{c.LARGURA_GENERO}} | {'Status':<{c.LARGURA_STATUS}}"
            )
            print(Fore.CYAN + "─" * largura_total + Style.RESET_ALL)

            # Exibe livros com pequenas pausas para melhor visualização
            contador_linhas = 0
            for livro in livros:
                if livro is None or len(livro) < 6:
                    continue

                id_livro = livro[0] if livro[0] else ""
                titulo = livro[1] if livro[1] else ""
                autor = livro[2] if livro[2] else ""
                ano = livro[3] if livro[3] else ""
                genero = livro[4] if livro[4] else ""
                status = livro[5] if livro[5] else ""

                titulo_formatado = (
                    titulo[: c.LARGURA_TITULO - 2]
                    if len(titulo) > c.LARGURA_TITULO - 2
                    else titulo
                )
                autor_formatado = (
                    autor[: c.LARGURA_AUTOR - 2]
                    if len(autor) > c.LARGURA_AUTOR - 2
                    else autor
                )
                genero_formatado = (
                    genero[: c.LARGURA_GENERO - 2]
                    if genero and len(genero) > c.LARGURA_GENERO - 2
                    else (genero or "")
                )
                status_color = (
                    Fore.GREEN
                    if status == self.constants.STATUS_DISPONIVEL
                    else Fore.YELLOW
                )

                print(
                    f"{Fore.WHITE}{id_livro:<{c.LARGURA_ID}} | {titulo_formatado:<{c.LARGURA_TITULO}} | "
                    + f"{autor_formatado:<{c.LARGURA_AUTOR}} | {str(ano):<{c.LARGURA_ANO}} | "
                    + f"{genero_formatado:<{c.LARGURA_GENERO}} | {status_color}{status:<{c.LARGURA_STATUS}}{Style.RESET_ALL}"
                )

                contador_linhas += 1
                # Pausa a cada 10 livros para não sobrecarregar a tela
                if contador_linhas % 10 == 0:
                    time.sleep(0.3)

            print(Fore.CYAN + "═" * largura_total + Style.RESET_ALL)
            print(
                Fore.GREEN
                + f"📚 Total de livros cadastrados: {len(livros)}"
                + Style.RESET_ALL
            )

            # Pausa para ver a contagem
            time.sleep(1)

            self.db.execute_query("SELECT status, COUNT(*) FROM livros GROUP BY status")
            status_count = self.db.fetch_all()

            if status_count:
                print(Fore.CYAN + "\n📊 ESTATÍSTICAS POR STATUS:" + Style.RESET_ALL)
                for status_item in status_count:
                    if status_item and len(status_item) >= 2:
                        status = status_item[0] if status_item[0] else "Desconhecido"
                        count = status_item[1] if status_item[1] else 0
                        status_color = (
                            Fore.GREEN
                            if status == self.constants.STATUS_DISPONIVEL
                            else Fore.YELLOW
                        )
                        print(
                            status_color
                            + f"  • {status}: {count} livros"
                            + Style.RESET_ALL
                        )
                        time.sleep(0.5)  # Pequena pausa entre estatísticas

            print(Fore.CYAN + "═" * largura_total + Style.RESET_ALL)

            # Pausa final para ver todo o relatório
            print(
                Fore.YELLOW
                + "\n⏳ Relatório completo. Revise as informações acima."
                + Style.RESET_ALL
            )
            time.sleep(2)
            input(
                Fore.CYAN + "\nPressione Enter para voltar ao menu..." + Style.RESET_ALL
            )

        except Exception as e:
            print(Fore.RED + f"❌ Erro ao gerar relatório: {str(e)}" + Style.RESET_ALL)
            time.sleep(2)

    # FUNÇÃO ADICIONAL: Para operações que precisam de confirmação visual
    def confirmar_operacao(self, mensagem: str, tempo_espera: int = 2) -> bool:
        """Exibe uma mensagem e aguarda confirmação com tempo de leitura"""
        print(Fore.YELLOW + f"\n⚠️ {mensagem}" + Style.RESET_ALL)
        time.sleep(tempo_espera)

        confirmacao = input(
            Fore.CYAN
            + "Pressione Enter para confirmar ou 'n' para cancelar: "
            + Style.RESET_ALL
        )
        return confirmacao.lower() != "n"

    # FUNÇÃO ADICIONAL: Para pausas inteligentes baseadas no tamanho do conteúdo
    def pausa_inteligente(self, linhas_exibidas: int):
        """Calcula tempo de pausa baseado na quantidade de informação"""
        if linhas_exibidas <= 5:
            time.sleep(1)
        elif linhas_exibidas <= 10:
            time.sleep(2)
        elif linhas_exibidas <= 20:
            time.sleep(3)
        else:
            time.sleep(4)
            input(
                Fore.CYAN
                + "\nMuita informação exibida. Pressione Enter quando terminar de ler..."
                + Style.RESET_ALL
            )
