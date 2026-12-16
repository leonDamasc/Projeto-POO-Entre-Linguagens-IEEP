import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.time.format.DateTimeParseException;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Scanner;
import java.util.UUID;

public class Main {

    static class Empresa {
        private final String name;
        private final String cnpj;
        private final String creationDate;
        private final List<Departamento> departments = new ArrayList<>();

        public Empresa(String name, String cnpj, String creationDate) {
            this.name = validarNome(name);
            this.cnpj = validarCnpj(cnpj);
            this.creationDate = validarData(creationDate);
        }

        private String validarNome(String valor) {
            if (valor == null || valor.trim().length() < 2) {
                throw new IllegalArgumentException("Nome da empresa inválido.");
            }
            return valor.trim();
        }

        private String validarCnpj(String valor) {
            if (valor == null) {
                throw new IllegalArgumentException("CNPJ inválido.");
            }
            String digitos = valor.replaceAll("\\D", "");
            if (digitos.length() != 14) {
                throw new IllegalArgumentException("CNPJ deve ter 14 dígitos.");
            }
            return digitos;
        }

        private String validarData(String valor) {
            if (valor == null) {
                throw new IllegalArgumentException("Data inválida.");
            }
            String texto = valor.trim();
            DateTimeFormatter formatter = DateTimeFormatter.ofPattern("dd/MM/yyyy");
            try {
                LocalDate.parse(texto, formatter);
                return texto;
            } catch (DateTimeParseException e) {
                throw new IllegalArgumentException("Data inválida ou inexistente. Use DD/MM/AAAA.");
            }
        }

        public void registerDepartment(Departamento department) {
            if (department != null && !departments.contains(department)) {
                departments.add(department);
            }
        }

        public String getName() {
            return name;
        }

        public String getCnpj() {
            return cnpj;
        }

        public String getCreationDate() {
            return creationDate;
        }

        public int getQtdDepartamentos() {
            return departments.size();
        }

        public List<Departamento> getDepartments() {
            return Collections.unmodifiableList(departments);
        }
    }

    static class Departamento {
        private final String nome;
        private final Empresa enterprise;
        private final List<Colaborador> colaboradores = new ArrayList<>();

        public Departamento(String nome, Empresa enterprise) {
            if (nome == null || nome.trim().length() < 2) {
                throw new IllegalArgumentException("Nome do departamento inválido.");
            }
            if (enterprise == null) {
                throw new IllegalArgumentException("Empresa é obrigatória.");
            }
            this.nome = nome.trim();
            this.enterprise = enterprise;
            this.enterprise.registerDepartment(this);
        }

        public void registerCollaborator(Colaborador colaborador) {
            if (colaborador != null && !colaboradores.contains(colaborador)) {
                colaboradores.add(colaborador);
            }
        }

        public String getNome() {
            return nome;
        }

        public Empresa getEnterprise() {
            return enterprise;
        }

        public int getQtdColaboradores() {
            return colaboradores.size();
        }

        public List<Colaborador> getColaboradores() {
            return Collections.unmodifiableList(colaboradores);
        }
    }

    static class Colaborador {
        private final String id;
        private String name;
        private int age;
        private String address;
        private String cpf;
        private Departamento department;

        public Colaborador(String name, int age, String address, String cpf, Departamento department) {
            this.id = UUID.randomUUID().toString().substring(0, 6);
            setName(name);
            setAge(age);
            setAddress(address);
            setCpf(cpf);
            setDepartment(department);
        }

        public void setName(String name) {
            if (name == null || name.trim().length() < 2) {
                throw new IllegalArgumentException("Nome do colaborador inválido.");
            }
            this.name = name.trim();
        }

        public void setAge(int age) {
            if (age < 18 || age > 110) {
                throw new IllegalArgumentException("Idade deve estar entre 18 e 110.");
            }
            this.age = age;
        }

        public void setAddress(String address) {
            if (address == null || address.trim().isEmpty()) {
                this.address = null;
                return;
            }
            String texto = address.trim();
            if (texto.length() < 4) {
                throw new IllegalArgumentException("Endereço muito curto.");
            }
            this.address = texto;
        }

        public void setCpf(String cpf) {
            if (cpf == null) {
                throw new IllegalArgumentException("CPF inválido.");
            }
            String digitos = cpf.replaceAll("\\D", "");
            if (digitos.length() != 11) {
                throw new IllegalArgumentException("CPF deve ter 11 dígitos.");
            }
            this.cpf = digitos;
        }

        public void setDepartment(Departamento department) {
            if (department == null) {
                throw new IllegalArgumentException("Departamento é obrigatório.");
            }
            if (!department.getEnterprise().getDepartments().contains(department)) {
                throw new IllegalArgumentException("Departamento não pertence à empresa.");
            }
            this.department = department;
            this.department.registerCollaborator(this);
        }

        public String getId() {
            return id;
        }

        public String getName() {
            return name;
        }

        public int getAge() {
            return age;
        }

        public String getAddress() {
            return address;
        }

        public String getCpf() {
            return cpf;
        }

        public Departamento getDepartment() {
            return department;
        }
    }

    public static void main(String[] args) {
        Scanner scanner = new Scanner(System.in);

        System.out.println("=== CADASTRO DE EMPRESA ===");
        Empresa empresa = null;
        while (empresa == null) {
            try {
                System.out.print("Nome da empresa: ");
                String nomeEmpresa = scanner.nextLine();
                System.out.print("CNPJ: ");
                String cnpj = scanner.nextLine();
                System.out.print("Data de criação (DD/MM/AAAA): ");
                String data = scanner.nextLine();

                empresa = new Empresa(nomeEmpresa, cnpj, data);
                System.out.println("Empresa '" + empresa.getName() + "' cadastrada!");
            } catch (IllegalArgumentException e) {
                System.out.println("Erro: " + e.getMessage() + " Tente novamente.\n");
            }
        }

        while (true) {
            System.out.println("\n--- MENU PRINCIPAL ---");
            System.out.println("[1] Cadastrar departamento");
            System.out.println("[2] Cadastrar colaborador");
            System.out.println("[3] Ver resumo da empresa");
            System.out.println("[0] Sair");
            System.out.print("Escolha uma opção: ");

            String opcao = scanner.nextLine().trim();

            if ("1".equals(opcao)) {
                try {
                    System.out.print("Nome do departamento: ");
                    String nomeDept = scanner.nextLine();
                    Departamento dept = new Departamento(nomeDept, empresa);
                    System.out.println(
                        "Departamento '" + dept.getNome() + "' registrado! Total: "
                            + empresa.getQtdDepartamentos()
                    );
                } catch (IllegalArgumentException e) {
                    System.out.println("Erro: " + e.getMessage());
                }
            } else if ("2".equals(opcao)) {
                List<Departamento> depts = empresa.getDepartments();
                if (depts.isEmpty()) {
                    System.out.println("Cadastre um departamento primeiro.");
                    continue;
                }

                System.out.println("Escolha o departamento:");
                for (int i = 0; i < depts.size(); i++) {
                    Departamento d = depts.get(i);
                    System.out.println(
                        "[" + (i + 1) + "] " + d.getNome()
                            + " (Colaboradores: " + d.getQtdColaboradores() + ")"
                    );
                }

                System.out.print("Número: ");
                int idx;
                try {
                    idx = Integer.parseInt(scanner.nextLine().trim()) - 1;
                } catch (NumberFormatException e) {
                    System.out.println("Digite um número válido.");
                    continue;
                }

                if (idx < 0 || idx >= depts.size()) {
                    System.out.println("Opção fora do intervalo.");
                    continue;
                }

                Departamento escolhido = depts.get(idx);

                try {
                    System.out.print("Nome do colaborador: ");
                    String nomeColab = scanner.nextLine();
                    System.out.print("Idade: ");
                    int idade = Integer.parseInt(scanner.nextLine().trim());
                    System.out.print("Endereço (opcional): ");
                    String endereco = scanner.nextLine();
                    System.out.print("CPF: ");
                    String cpf = scanner.nextLine();

                    Colaborador colab = new Colaborador(nomeColab, idade, endereco, cpf, escolhido);
                    System.out.println(
                        "Colaborador '" + colab.getName() + "' (ID: " + colab.getId()
                            + ") adicionado a '" + escolhido.getNome() + "'! Total: "
                            + escolhido.getQtdColaboradores()
                    );
                } catch (NumberFormatException e) {
                    System.out.println("Erro: idade deve ser um número inteiro.");
                } catch (IllegalArgumentException e) {
                    System.out.println("Erro: " + e.getMessage());
                }
            } else if ("3".equals(opcao)) {
                System.out.println("\n=========================================");
                System.out.println("Empresa: " + empresa.getName());
                System.out.println("CNPJ: " + empresa.getCnpj() + " | Criação: " + empresa.getCreationDate());
                System.out.println("Departamentos (" + empresa.getQtdDepartamentos() + "):");
                for (Departamento d : empresa.getDepartments()) {
                    System.out.println("  - " + d.getNome() + ": " + d.getQtdColaboradores() + " colaborador(es)");
                    for (Colaborador c : d.getColaboradores()) {
                        System.out.println("      * " + c.getName() + " (ID: " + c.getId() + ")");
                    }
                }
                System.out.println("=========================================");
            } else if ("0".equals(opcao)) {
                System.out.println("A encerrar...");
                break;
            } else {
                System.out.println("Opção inválida.");
            }
        }

        scanner.close();
    }
}

