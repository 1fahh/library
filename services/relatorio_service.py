import time

import questionary
from colorama import Fore, Style

from database.db_connection import DatabaseConnection

class RelatorioService:
    def __init__(self, db_connection: DatabaseConnection, constants):
        self.db: DatabaseConnection = db_connection
        self.constants = constants

    def relatorio_livros(self, adicionar_livro_callback=None):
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
                    if adicionar_livro_callback:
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
                            adicionar_livro_callback()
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
