import datetime
import time
from typing import Optional

from colorama import Fore, Style

from database.db_connection import DatabaseConnection

class EmprestimoService:
    def __init__(self, db_connection: DatabaseConnection, constants) -> None:
        self.db: DatabaseConnection = db_connection
        self.constants = constants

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

                # Resumo do empréstimo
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

                time.sleep(3)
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

                # Resumo da devolução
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

                time.sleep(3)
                input(
                    Fore.CYAN + "\nPressione Enter para continuar..." + Style.RESET_ALL
                )
                return True
            return False
        except Exception as e:
            print(Fore.RED + f"❌ Erro ao devolver livro: {str(e)}" + Style.RESET_ALL)
            time.sleep(2)
            return False

    def exibir_historico(self, id_livro: str) -> Optional[str]:
        try:
            self.db.execute_query(
                "SELECT historico FROM livros WHERE id_livro = %s", (id_livro,)
            )
            resultado = self.db.fetch_one()
            if resultado and resultado[0]:
                print(Fore.CYAN + "\nHistórico de movimentações:")
                print(Fore.WHITE + resultado[0] + Style.RESET_ALL)
                return resultado[0]
            else:
                print(
                    Fore.YELLOW
                    + "Nenhum histórico encontrado para este livro."
                    + Style.RESET_ALL
                )
                return None
        except Exception as e:
            print(Fore.RED + f"❌ Erro ao buscar histórico: {str(e)}" + Style.RESET_ALL)
            return None
