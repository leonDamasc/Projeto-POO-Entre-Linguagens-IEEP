from datetime import datetime
import re
import secrets
from typing import List, Optional

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    PrivateAttr,
    ValidationError,
    field_validator,
    model_validator,
)
from pydantic_core import PydanticCustomError


class Empresa(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        arbitrary_types_allowed=True,
    )

    name: str
    cnpj: str
    creation_date: str
    departments: List["Departamento"] = Field(default_factory=list)

    @field_validator("name")
    @classmethod
    def check_name(cls, prompt_name: str) -> str:
        texto = prompt_name.strip()
        if not re.match(r"^[A-Za-zÀ-ÿ0-9\s.&-]+$", texto):
            raise PydanticCustomError(
                "entrada_invalida",
                "A entrada '{entrada}' é inválida! Escreva o nome da empresa no campo.",
                {"entrada": prompt_name},
            )
        return texto

    @field_validator("cnpj")
    @classmethod
    def check_cnpj(cls, prompt_cnpj: str) -> str:
        texto = prompt_cnpj.strip()
        match = re.match(
            r"^(\d{2})\.(\d{3})\.(\d{3})/(\d{4})-(\d{2})$|^(\d{14})$",
            texto,
        )
        if not match:
            raise PydanticCustomError(
                "entrada_invalida",
                "A entrada '{entrada}' é inválida! Escreva seu CNPJ no campo.",
                {"entrada": prompt_cnpj},
            )
        if match.group(1):
            return (
                f"{match.group(1)}{match.group(2)}{match.group(3)}"
                f"{match.group(4)}{match.group(5)}"
            )
        return match.group(6)

    @field_validator("creation_date")
    @classmethod
    def check_data(cls, prompt_data: str) -> str:
        texto = prompt_data.strip()
        match = re.match(
            r"^(\d{2})/(\d{2})/(\d{4})$|^(\d{2})(\d{2})(\d{4})$",
            texto,
        )
        if not match:
            raise PydanticCustomError(
                "entrada_invalida",
                "A entrada '{entrada}' é inválida! Escreva uma data no formato DD/MM/AAAA.",
                {"entrada": prompt_data},
            )
        if match.group(1):
            dia, mes, ano = match.group(1), match.group(2), match.group(3)
        else:
            dia, mes, ano = match.group(4), match.group(5), match.group(6)

        data_formatada = f"{dia}/{mes}/{ano}"
        try:
            datetime.strptime(data_formatada, "%d/%m/%Y")
        except ValueError as exc:
            raise PydanticCustomError(
                "data_inexistente",
                "A data '{entrada}' não existe no calendário!",
                {"entrada": prompt_data},
            ) from exc
        return data_formatada

    @property
    def list_departments(self) -> List["Departamento"]:
        return self.departments

    def register_department(self, department: "Departamento") -> None:
        if department not in self.departments:
            self.departments.append(department)


class Departamento(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    nome: str
    enterprise: Empresa
    _colaboradores: list["Colaborador"] = PrivateAttr(default_factory=list)

    @property
    def qtd_colaboradores(self) -> int:
        return len(self._colaboradores)

    def register_collaborator(self, colaborador: "Colaborador") -> None:
        if colaborador not in self._colaboradores:
            self._colaboradores.append(colaborador)

    def listar_colaboradores(self) -> List[str]:
        return [f"{c.name} (ID: {c.id})" for c in self._colaboradores]

    @model_validator(mode="after")
    def link_company(self) -> "Departamento":
        self.enterprise.register_department(self)
        return self


class Colaborador(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        arbitrary_types_allowed=True,
    )

    id: str = Field(default_factory=lambda: secrets.token_hex(6))
    name: Optional[str] = None
    age: Optional[int] = None
    address: Optional[str] = None
    cpf: Optional[str] = None
    department: Departamento

    @field_validator("name")
    @classmethod
    def check_name(cls, prompt_name: Optional[str]) -> Optional[str]:
        if prompt_name is None:
            return None
        texto = prompt_name.strip()
        if not re.match(r"^[A-Za-zÀ-ÿ\s]+$", texto):
            raise PydanticCustomError(
                "entrada_invalida",
                "A entrada '{entrada}' é inválida! Escreva seu nome no campo.",
                {"entrada": prompt_name},
            )
        return texto

    @field_validator("age")
    @classmethod
    def check_age(cls, prompt_age: Optional[int]) -> Optional[int]:
        if prompt_age is None:
            return None
        if prompt_age < 18 or prompt_age > 110:
            raise PydanticCustomError(
                "entrada_invalida",
                "A entrada '{entrada}' é inválida! Escreva sua idade no campo.",
                {"entrada": prompt_age},
            )
        return prompt_age

    @field_validator("address")
    @classmethod
    def check_address(cls, prompt_address: Optional[str]) -> Optional[str]:
        if prompt_address is None:
            return None
        texto = prompt_address.strip()
        if not re.match(r"^[A-Za-zÀ-ÿ0-9.,\s-]+$", texto) or len(texto) < 4:
            raise PydanticCustomError(
                "entrada_invalida",
                "A entrada '{entrada}' é inválida! Escreva seu endereço no campo.",
                {"entrada": prompt_address},
            )
        return texto

    @field_validator("cpf")
    @classmethod
    def check_cpf(cls, prompt_cpf: Optional[str]) -> Optional[str]:
        if prompt_cpf is None:
            return None
        texto = prompt_cpf.strip()
        match = re.match(
            r"^(\d{3})\.(\d{3})\.(\d{3})-(\d{2})$|^(\d{11})$",
            texto,
        )
        if not match:
            raise PydanticCustomError(
                "entrada_invalida",
                "A entrada '{entrada}' é inválida! Escreva seu CPF no campo.",
                {"entrada": prompt_cpf},
            )
        if match.group(1):
            return f"{match.group(1)}{match.group(2)}{match.group(3)}{match.group(4)}"
        return match.group(5)

    @model_validator(mode="after")
    def check_and_link_department(self) -> "Colaborador":
        if self.department not in self.department.enterprise.list_departments:
            raise PydanticCustomError(
                "valor_invalido",
                "O valor inserido '{entrada}' é inválido! Departamento não pertence à empresa.",
                {"entrada": self.department.nome},
            )
        self.department.register_collaborator(self)
        return self

    def _apply_state(self, **new_values: object) -> None:
        state = self.model_dump(exclude={"department"})
        state["department"] = self.department
        state.update(new_values)
        new_state_validated = self.model_validate(state)
        for field_name in new_values:
            setattr(self, field_name, getattr(new_state_validated, field_name))

    def transfer_to_department(self, new_department: Departamento) -> None:
        if self in self.department._colaboradores:
            self.department._colaboradores.remove(self)
        self._apply_state(department=new_department)


def solicitar_dado(mensagem: str) -> str:
    while True:
        valor = input(mensagem).strip()
        if valor:
            return valor
        print("Campo obrigatório. Tente novamente.")


def cadastrar_empresa() -> Empresa:
    print("\n=== CADASTRO DE EMPRESA ===")
    while True:
        try:
            name = solicitar_dado("Nome da empresa: ")
            cnpj = solicitar_dado("CNPJ: ")
            creation_date = solicitar_dado("Data de criação (DD/MM/AAAA): ")
            empresa = Empresa(name=name, cnpj=cnpj, creation_date=creation_date)
            print(f"\nEmpresa '{empresa.name}' cadastrada com sucesso!")
            return empresa
        except ValidationError as err:
            print("\nErro na validação dos dados da empresa:")
            for erro in err.errors():
                print(f" - {erro['msg']}")
            print("Por favor, preencha os dados da empresa novamente.\n")


def cadastrar_departamento(empresa: Empresa) -> Departamento:
    print(f"\n=== NOVO DEPARTAMENTO ({empresa.name}) ===")
    while True:
        try:
            nome = solicitar_dado("Nome do departamento: ")
            dept = Departamento(nome=nome, enterprise=empresa)
            print(
                f"Departamento '{dept.nome}' registrado! "
                f"Total de departamentos na empresa: {len(empresa.list_departments)}"
            )
            return dept
        except ValidationError as err:
            print("\nErro ao cadastrar departamento:")
            for erro in err.errors():
                print(f" - {erro['msg']}")


def escolher_departamento(empresa: Empresa) -> Optional[Departamento]:
    if not empresa.list_departments:
        print("\nNenhum departamento cadastrado ainda. Cadastre um departamento primeiro.")
        return None

    print("\nDepartamentos disponíveis:")
    for idx, dept in enumerate(empresa.list_departments, start=1):
        print(f"  [{idx}] {dept.nome} (Colaboradores: {dept.qtd_colaboradores})")

    while True:
        escolha = input("Escolha o número do departamento: ").strip()
        if escolha.isdigit():
            indice = int(escolha) - 1
            if 0 <= indice < len(empresa.list_departments):
                return empresa.list_departments[indice]
        print("Opção inválida. Digite um número da lista.")


def cadastrar_colaborador(empresa: Empresa) -> None:
    dept = escolher_departamento(empresa)
    if not dept:
        return

    print(f"\n=== NOVO COLABORADOR ({dept.nome}) ===")
    while True:
        try:
            name = solicitar_dado("Nome completo: ")
            while True:
                idade_raw = solicitar_dado("Idade: ")
                try:
                    age = int(idade_raw)
                    break
                except ValueError:
                    print("Digite um número inteiro para a idade.")

            address = input("Endereço (opcional, Enter para pular): ").strip() or None
            cpf = solicitar_dado("CPF: ")

            colab = Colaborador(
                name=name,
                age=age,
                address=address,
                cpf=cpf,
                department=dept,
            )
            print(
                f"\nColaborador '{colab.name}' (ID: {colab.id}) registrado em '{dept.nome}'! "
                f"Agora '{dept.nome}' tem {dept.qtd_colaboradores} colaborador(es)."
            )
            return
        except ValidationError as err:
            print("\nErro ao cadastrar colaborador:")
            for erro in err.errors():
                print(f" - {erro['msg']}")
            print("Tente novamente.\n")


def exibir_resumo(empresa: Empresa) -> None:
    print("\n" + "=" * 45)
    print(f"EMPRESA: {empresa.name}")
    print(f"CNPJ: {empresa.cnpj} | Fundação: {empresa.creation_date}")
    print(f"Departamentos ({len(empresa.list_departments)}):")
    if not empresa.list_departments:
        print("  (nenhum departamento)")
    for dept in empresa.list_departments:
        print(f"  - {dept.nome}: {dept.qtd_colaboradores} colaborador(es)")
        for nome_colab in dept.listar_colaboradores():
            print(f"      * {nome_colab}")
    print("=" * 45)


def menu_principal() -> None:
    print("Bem-vindo ao Gerenciador de Empresa, Departamentos e Colaboradores!")
    empresa = cadastrar_empresa()

    while True:
        print("\n--- MENU PRINCIPAL ---")
        print("[1] Cadastrar departamento")
        print("[2] Cadastrar colaborador")
        print("[3] Ver resumo da empresa")
        print("[0] Sair")

        opcao = input("Escolha uma opção: ").strip()
        if opcao == "1":
            cadastrar_departamento(empresa)
        elif opcao == "2":
            cadastrar_colaborador(empresa)
        elif opcao == "3":
            exibir_resumo(empresa)
        elif opcao == "0":
            print("Encerrando o programa. Até mais!")
            break
        else:
            print("Opção inválida. Tente novamente.")


if __name__ == "__main__":
    menu_principal()

