import datetime
import os
import time

from colorama import Fore, Style, init

from database.db_connection import DatabaseConnection
from services.biblioteca_service import BibliotecaService
from utils.cli_helper import CLIHelper

init(autoreset=True)

def exibir_boas_vindas() -> None:
    """Exibe uma animação de boas-vindas com cabeçalho estilizado."""
    os.system("cls" if os.name == "nt" else "clear")
    CLIHelper.exibir_cabecalho()
    print(Fore.YELLOW + "🔄 Iniciando sistema", end="")
    for _ in range(3):
        time.sleep(0.5)
        print(".", end="", flush=True)
    print(Style.RESET_ALL)
    time.sleep(0.5)
    print(Fore.GREEN + "✅ Sistema pronto para uso!" + Style.RESET_ALL)
    print(
        Fore.CYAN
        + "\nDigite 'menu' para a interface interativa ou 'ajuda' para comandos.\n"
        + Style.RESET_ALL
    )


def main() -> None:
    # Exibe a animação de boas-vindas
    exibir_boas_vindas()

    # Inicializa a conexão com o banco de dados
    try:
        db_connection = DatabaseConnection(
            host="localhost",
            port=3306,
            user="library",
            password="123",
            database="umc-library",
        )
        print(Fore.YELLOW + "🔄 Conectando ao banco de dados..." + Style.RESET_ALL)
        time.sleep(0.5)

        # Se não conseguir conectar, tenta criar o banco de dados
        if not db_connection.is_connected():
            print(
                Fore.YELLOW
                + "⚠️ Banco de dados não encontrado. Tentando criar..."
                + Style.RESET_ALL
            )
            if db_connection.create_database_if_not_exists():
                print(
                    Fore.GREEN
                    + "✅ Banco de dados criado com sucesso!"
                    + Style.RESET_ALL
                )
                db_connection.connect()
            else:
                print(
                    Fore.RED
                    + "❌ Não foi possível criar o banco de dados."
                    + Style.RESET_ALL
                )

        if not db_connection.is_connected():
            print(
                Fore.RED
                + "❌ Falha na conexão com o banco de dados. Encerrando..."
                + Style.RESET_ALL
            )
            return

        print(
            Fore.GREEN
            + "🔗 Conexão com o banco de dados estabelecida!"
            + Style.RESET_ALL
        )

    except Exception as e:
        print(
            Fore.RED + f"❌ Erro ao conectar ao banco de dados: {e}" + Style.RESET_ALL
        )
        return

    # Inicializa o serviço da biblioteca
    biblioteca = BibliotecaService(db_connection)

    # Loop principal
    while True:
        try:
            comando = input(
                Fore.CYAN + "📝 Digite um comando: " + Style.RESET_ALL
            ).strip()

            if not comando:
                print(
                    Fore.YELLOW
                    + "⚠️ Por favor, digite um comando válido."
                    + Style.RESET_ALL
                )
                continue

            if comando.lower() == "menu":
                biblioteca.menu_principal()
                continue

            partes = CLIHelper.processar_comando(comando)

            if not partes:
                print(
                    Fore.RED
                    + "❌ Comando inválido. Digite 'ajuda' para ver os comandos disponíveis."
                    + Style.RESET_ALL
                )
                continue

            cmd = partes[0].lower()

            if cmd == "sair":
                print(
                    Fore.CYAN + "\n🔹 Encerrando o sistema. Até logo!" + Style.RESET_ALL
                )
                print(Fore.YELLOW + "Fechando conexão", end="")
                for _ in range(3):
                    time.sleep(0.5)
                    print(".", end="", flush=True)
                print(Style.RESET_ALL)
                db_connection.close()
                break

            elif cmd == "ajuda":
                CLIHelper.exibir_ajuda()

            elif cmd == "adicionar" and len(partes) >= 6:
                id_livro, titulo, autor, ano_str, genero = partes[1:6]
                try:
                    ano = int(ano_str)
                    if ano <= 0 or ano > datetime.date.today().year:
                        print(Fore.RED + "❌ Erro: Ano inválido." + Style.RESET_ALL)
                        continue
                    biblioteca.livro_service.adicionar_livro(
                        id_livro, titulo, autor, ano, genero
                    )
                except ValueError:
                    print(
                        Fore.RED
                        + "❌ Erro: O ano deve ser um número inteiro."
                        + Style.RESET_ALL
                    )

            elif cmd == "consultar_id" and len(partes) >= 2:
                id_livro = partes[1]
                biblioteca.consultar_por_id(id_livro)

            elif cmd == "consultar_titulo" and len(partes) >= 2:
                titulo = " ".join(partes[1:])  # Suporta títulos com espaços
                biblioteca.consultar_por_titulo(titulo)

            elif cmd == "atualizar" and len(partes) >= 4:
                id_livro, campo = partes[1], partes[2]
                novo_valor_str = " ".join(partes[3:])
                if campo.lower() == "ano_publicacao":
                    try:
                        novo_valor_int = int(novo_valor_str)
                        if (
                            novo_valor_int <= 0
                            or novo_valor_int > datetime.date.today().year
                        ):
                            print(Fore.RED + "❌ Erro: Ano inválido." + Style.RESET_ALL)
                            continue
                        biblioteca.atualizar_livro(id_livro, campo, novo_valor_int)
                    except ValueError:
                        print(
                            Fore.RED
                            + "❌ Erro: O ano deve ser um número inteiro."
                            + Style.RESET_ALL
                        )
                        continue
                else:
                    biblioteca.atualizar_livro(id_livro, campo, novo_valor_str)

            elif cmd == "remover" and len(partes) >= 2:
                id_livro = partes[1]
                biblioteca.livro_service.remover_livro(id_livro)

            elif cmd == "alugar" and len(partes) >= 3:
                id_livro, nome_cliente = (
                    partes[1],
                    " ".join(partes[2:-1])
                    if len(partes) >= 4 and partes[-1].isdigit()
                    else " ".join(partes[2:]),
                )
                dias = 14  # Padrão
                if len(partes) >= 4 and partes[-1].isdigit():
                    try:
                        dias = int(partes[-1])
                        if dias <= 0:
                            print(
                                Fore.RED
                                + "❌ Erro: O número de dias deve ser positivo."
                                + Style.RESET_ALL
                            )
                            continue
                    except ValueError:
                        print(
                            Fore.RED
                            + "❌ Erro: O número de dias deve ser um inteiro."
                            + Style.RESET_ALL
                        )
                        continue
                biblioteca.alugar_livro(id_livro, nome_cliente, dias)

            elif cmd == "devolver" and len(partes) >= 2:
                id_livro = partes[1]
                biblioteca.devolver_livro(id_livro)

            elif cmd == "relatorio":
                biblioteca.relatorio_livros()

            else:
                print(
                    Fore.RED
                    + "❌ Comando inválido ou incompleto. Digite 'ajuda' para ajuda."
                    + Style.RESET_ALL
                )

        except KeyboardInterrupt:
            print(
                Fore.YELLOW + "\n⚠️ Operação cancelada pelo usuário." + Style.RESET_ALL
            )
        except Exception as e:
            print(Fore.RED + f"❌ Erro inesperado: {e}" + Style.RESET_ALL)


if __name__ == "__main__":
    main()
