
# 🚗 Sistema de Locadora de Veículos

Projeto Integrador desenvolvido para a disciplina de Introdução à Programação do curso de Ciência da Computação da UNIESP.

**Desenvolvedor:** Alysson Henrique Patrício da Silva

## 📌 Sobre o projeto

O objetivo é desenvolver um sistema de gerenciamento de locações de veículos utilizando Python.

O projeto começou como uma atividade acadêmica e foi expandido para explorar banco de dados, geração de documentos, análise de dados, dashboards e Machine Learning.

## 🛠️ Tecnologias utilizadas

- Python — Lógica e regras de negócio
- SQLite — Persistência dos dados
- ReportLab — Geração de comprovantes PDF
- CSV — Exportação de registros
- Pandas e NumPy — Tratamento e análise de dados
- Streamlit — Dashboard interativo
- Scikit-learn — Experimento de Machine Learning
- Matplotlib — Visualizações nos notebooks
- Git — Controle de versão

## ✅ Funcionalidades

- Cadastro de veículos, clientes e colaboradores
- Consulta de veículos disponíveis
- Registro de locações
- Seguro de 25% sobre o aluguel
- Descontos por duração da locação
- Geração de comprovantes
- Controle de devoluções
- Armazenamento em SQLite
- Relatórios gerenciais
- Exportação PDF e CSV
- Análise de dados com Pandas
- Dashboard interativo
- Experimento de previsão de demanda

## 📸 Demonstração do Projeto

### Dashboard Gerencial

Painel interativo desenvolvido com Streamlit e Pandas,
apresentando indicadores financeiros, filtros e análises
das locações.

![Dashboard Gerencial](assets/screenshots/04-dashboard.png)

### Experimento de Machine Learning

Comparação entre os valores observados, as previsões do
Random Forest e um modelo de referência simples.

O experimento utiliza dados sintéticos e não representa
uma previsão comercial validada.


![Machine Learning](assets/screenshots/05-Machine-Learning.png)


### Outras evidências de funcionamento

- [Menu principal da aplicação](assets/screenshots/01-menu-principal.png)
- [Locação e cálculos financeiros](assets/screenshots/02-locacao.png)
- [Comprovante gerado em PDF](assets/screenshots/03-comprovante-pdf.png)
- [14 testes automatizados aprovados](assets/screenshots/06-testes.png)


### Regras de desconto

| Duração | Desconto |
|---|---|
| Até 5 dias | 0% |
| 6 a 15 dias | 5% |
| 16 a 30 dias | 10% |
| Acima de 30 dias | 20% |

A aplicação permite configurar se o desconto incide sobre o aluguel ou sobre o total com seguro.

## 📂 Organização do código

- `main.py`: inicialização da aplicação
- `portfolio.py`: menu principal
- `funcoes.py`: regras de negócio
- `armazenamento.py`: integração com SQLite
- `comprovante_pdf.py`: geração de PDF
- `exportacao_csv.py`: exportação CSV
- `analise_dados.py`: indicadores com Pandas
- `ml_demanda.py`: experimento preditivo
- `dashboard.py`: dashboard Streamlit
- `tests/`: testes automatizados
- `notebooks/`: análises no Google Colab
- `planilhas/`: planilha demonstrativa

## 💻 Como executar

### 1. Criar o ambiente virtual

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Instalar as dependências

```bash
python -m pip install -r requirements.txt
```

### 3. Iniciar a locadora

```bash
python main.py
```

### 4. Abrir o dashboard

Em outro terminal:

```bash
python -m streamlit run dashboard.py
```

Para visualizar os indicadores operacionais, primeiro exporte as locações em CSV pelo menu principal.

### 5. Executar os testes

```bash
python -m unittest discover -s tests -v
```

## 📊 Análise de dados

O módulo Pandas calcula:

- Quantidade de locações
- Valores contratados
- Seguros e descontos
- Duração média dos contratos
- Ranking de modelos
- Indicadores mensais

Os valores contratados não representam necessariamente pagamentos recebidos.

## 🤖 Machine Learning

Foi desenvolvido um experimento de previsão mensal de locações utilizando Random Forest Regressor.

O modelo utiliza informações de meses anteriores, médias móveis e tendências.

As previsões são avaliadas pelo Erro Absoluto Médio (MAE) e comparadas com uma referência simples.

**Importante:** a demonstração utiliza dados sintéticos. Seus resultados não constituem previsões comerciais validadas.

## 🔒 Privacidade

O banco de dados local, os comprovantes e os relatórios operacionais não são publicados no repositório.

Os dados disponibilizados para demonstração são fictícios.

## 📚 Contexto acadêmico

Este projeto foi desenvolvido como parte da minha formação em Ciência da Computação.

Seu objetivo é demonstrar a aplicação prática de conceitos de programação, estruturas de dados, persistência, modularização e análise de informações.

## ⚠️ Limitações

Esta é uma aplicação educacional e de portfólio, não um sistema comercial de locação pronto para produção.

O experimento de Machine Learning necessita de histórico real e validações adicionais antes de qualquer uso operacional.

## 👨‍💻 Autor

**Alysson Henrique Patrício da Silva**

Estudante de Ciência da Computação — UNIESP
