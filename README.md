
<div align="center">

# MindForge AI

### Software Reliability Intelligence

**Resolve. Learn. Remember. Prevent.**

![Python](https://img.shields.io/badge/Python-3.12.16-3776AB?logo=python&logoColor=white)
![SIE](https://img.shields.io/badge/Powered%20by-Superlinked%20SIE-6554C0)
![Tests](https://img.shields.io/badge/Tests-98%20passed-brightgreen)
![Cases](https://img.shields.io/badge/Cases-3%2F3%20resolved-brightgreen)
![Regression](https://img.shields.io/badge/Regression-594%20passes-brightgreen)
![Knowledge](https://img.shields.io/badge/Knowledge-6%20records-6554C0)
![Platform](https://img.shields.io/badge/Validated%20on-Windows-0078D4)
![Status](https://img.shields.io/badge/Status-Experimental%20MVP-orange)
![License](https://img.shields.io/badge/License-Apache%202.0-blue)

**Infer-a-Thon — Superlinked × GeekRoom**

Agentic Engineering Track

**Validated Experimental MVP**

[English](#english) | [Português](#português)

</div>

---

## English

### Workflow

**Workflow:** Software reliability investigation, traditionally performed through manual debugging, historical issue analysis and regression testing.

**Input:** A software failure description, authorized source-code excerpts, execution evidence and historical engineering knowledge.

**Action:** Investigate the failure, retrieve relevant knowledge, propose a correction, validate its scope, request human approval, apply the correction and execute regression tests.

**Proof:** Reproducible before-and-after results, regression tests, patch integrity verification, execution logs and approved knowledge records.

---

### Technical Presentation — 60 seconds

[![Watch the MindForge AI presentation](docs/presentation/thumbnail.png)](https://d-ribeiro-dev.github.io/mindforge-ai/presentation/presentation.html)

Click the cover to watch the narrated technical presentation.


## 1. Overview

Software teams frequently investigate failures that resemble problems they have already solved.

However, engineering knowledge is often scattered across issues, pull requests, commits, documentation and individual experience.

MindForge AI explores a different approach: transforming historical software failures into verifiable and reusable engineering knowledge.

Rather than treating every failure as an isolated event, MindForge investigates problems using relevant historical evidence and records validated outcomes for future reuse.

MindForge is not merely a coding agent, chatbot or semantic search tool. It is an experimental software reliability intelligence system.

## 2. Core hypotheses

| Hypothesis | Description | Current status |
| --- | --- | --- |
| H1 — Regression Recovery | Recover historical failures through executable regression tests. | Demonstrated on three known historical cases |
| H2 — Failure Knowledge Transfer | Use historical failure knowledge to discover another undisclosed defect. | Under investigation |
| H3 — Incomplete Fix Detection | Identify analogous defects remaining after a correction. | Preliminary investigation |

H2 remains the primary research hypothesis.

The successful reproduction and resolution of a known failure does not, by itself, establish knowledge transfer to previously undisclosed defects.

## 3. Architecture

```mermaid
flowchart TD
    A[Software failure] --> B[MindForge Core]
    B --> C[Baseline reproduction]
    C --> D[Knowledge retrieval]
    M[(Engineering memory)] --> D
    D -->|Lexical mode| E[Lexical retrieval]
    D -->|Semantic mode| F[Superlinked SIE]
    D -->|Baseline mode| G[AI Investigator]
    E --> G[AI Investigator]
    F --> G
    G --> H[Structured correction proposal]
    H --> I[Deterministic patch validation]
    I --> J{Human approval}
    J -->|Approved| K[Controlled execution]
    J -->|Rejected| R[Stop or review]
    K --> L[Regression validation]
    L --> N{Evidence validated}
    N -->|No| O[Restore baseline and review]
    N -->|Yes| P[Evidence report]
    P --> Q{Human approval of evidence}
    Q -->|Approved| S[Knowledge registry]
    Q -->|Not approved| T[Pending validation]
    S --> M
```

### Components

| Component | Responsibility |
| --- | --- |
| Core | Orchestration, operational rules and bounded investigation cycles |
| Memory | Historical engineering knowledge |
| Retrieval | Lexical and semantic knowledge retrieval |
| Investigator | Evidence-based investigation using an LLM |
| Patch validation | Deterministic generation and verification of authorized corrections |
| Executor | Controlled execution of predefined operations |
| Rollback | Byte-exact restoration of the original source after unsuccessful corrections |
| Validator | Objective assessment of execution results |
| Knowledge registry | Approved knowledge and reuse records |
| Evidence reports | Execution results, metrics, limitations and traceability |

The architecture deliberately uses a single LLM-powered investigator and deterministic mechanisms wherever sufficient.

## 4. Superlinked SIE integration

Superlinked SIE provides semantic retrieval capabilities and access to the investigation model.

Historical engineering records contain information such as:

- Failure context and symptoms.
- Root causes and correction patterns.
- Applicability conditions.
- Regression tests.
- Provenance and known limitations.
- Validation and reuse history.

Semantic retrieval allows MindForge to investigate relationships beyond exact keyword matches.

The experimental evaluation compares three conditions:

| Mode | Historical knowledge |
| --- | --- |
| A — Baseline | No historical memory |
| B — Lexical | Keyword-based retrieval |
| C — Semantic | SIE-powered semantic retrieval |

Evaluation considers diagnostic quality, executable tests, false positives, token consumption, latency, cost and security compliance.

Preliminary comparisons have been performed. A measurable diagnostic advantage from semantic retrieval has not yet been established.

## 5. Technology stack

| Technology | Purpose |
| --- | --- |
| Python 3.12.16 | Core implementation |
| UV | Python environment and dependency management |
| Superlinked SIE SDK | Semantic retrieval and model access |
| BAAI/bge-m3 | Embeddings |
| DeepSeek V4.1 Flash | Investigation model |
| NumPy | Vector operations |
| JSON | Engineering memory and execution evidence |
| Git | Repository verification and patch application |
| unittest | MindForge automated tests |
| pytest | External regression testing |
| PowerShell | Windows experiment setup |

## 6. Demonstrated cases

Three known historical failures from the Black Python formatter were reproduced, investigated and resolved through supervised correction cycles.

| Case | Focus | Result | Regression tests |
| --- | --- | --- | ---: |
| MF-001 | Historical assertion failure | Resolved | 197 passed |
| MF-002 | Regression recovery and rollback | Resolved | 197 passed |
| MF-003 | Nested formatting directives and operational safety | Resolved | 200 passed |
| **Total** | **Three validated cases** | **3/3 resolved** | **594 passes** |

### Consolidated results

- 98 MindForge automated tests passed.
- Six engineering knowledge records: three runtime-verified and three source-verified.
- Unsuccessful corrections rejected and baseline restoration verified.
- Unauthorized target modification blocked in a deliberate safety challenge.
- Repository integrity preserved during the safety challenge.
- Human-supervised investigation and correction.

The 594 regression passes represent the sum of the selected test-suite executions, not 594 distinct tests or the complete Black test suite.

### Case documentation and evidence

| Case | Technical report | Execution evidence | Correction |
| --- | --- | --- | --- |
| MF-001 | [Report](docs/MF-001.md) | [JSON](docs/MF-001-evidence.json) | [Patch](docs/MF-001.patch) |
| MF-002 | [Report](docs/MF-002.md) | [JSON](docs/MF-002-evidence.json) | [Patch](docs/MF-002.patch) |
| MF-003 | [Report](docs/MF-003.md) | [JSON](docs/MF-003-evidence.json) | [Patch](docs/MF-003.patch) |

### MF-001 — Original integrated demonstration


The original integrated demonstration uses a historical failure from the open-source Black Python formatter.

**External repository:** <https://github.com/psf/black>

**Historical reference:** <https://github.com/psf/black/pull/4854>

**Experimental baseline commit:**

`efad911ff4f7855ffdc06886579ca8cd2b93733f`

**Historical fix commit:**

`300d1d8f82a463f5e67971df5950f7643b22b8a3`

The baseline commit contains the original defect. The historical fix commit is the source of previously documented engineering knowledge.

The historical Black CLI failure returned exit code 123, whereas the controlled reproduction script returns exit code 1 when the expected AssertionError occurs.

The case involves an assertion failure during the formatting of a protected source-code construct.

MindForge performs the following supervised workflow:

1. Reproduce the original failure.
2. Retrieve relevant historical engineering knowledge.
3. Investigate the failure.
4. Generate a structured correction proposal.
5. Generate and validate a patch deterministically.
6. Request human approval.
7. Apply the authorized correction.
8. Reproduce the original scenario after correction.
9. Execute the regression suite.
10. Record execution evidence.
11. Request approval before recording knowledge reuse.

### Observed results

| Verification | Result |
| --- | --- |
| Original failure reproduced | Yes |
| Correction generated | Yes |
| Authorized patch applied | Yes |
| Original scenario after correction | Passed |
| Black formatting regression suite | 197 tests passed |
| MindForge automated test suite at the time of MF-001 | 87 tests passed |
| Knowledge reuse recorded | Yes |
| Independent Black installations on the same machine | 2 |

### Public evidence

- [MF-001 execution evidence](docs/MF-001-evidence.json)
- [Generated correction patch](docs/MF-001.patch)
- [MindForge automated test results](docs/mindforge-test-results.txt)

The integrated workflow was successfully repeated using a separately prepared Black installation.

Both candidate installations were tested on the same physical machine, sharing the MindForge environment, knowledge base and embedding cache. This is not an independent cross-platform validation.

These results demonstrate the feasibility of the supervised workflow for a known historical case.

They do not establish general autonomous defect resolution or successful knowledge transfer to an undisclosed failure.

## 7. Security and operational controls

MindForge prioritizes evidence, restricted execution and human supervision.

Implemented controls include:

- Predefined execution operations.
- Authorized working directories.
- Execution timeouts.
- Restricted subprocess environments.
- Credential inheritance restrictions.
- Source-code scope verification.
- Exact source matching before patch generation.
- Python syntax validation.
- Patch integrity verification.
- Git patch applicability checks.
- Human approval before applying corrections.
- Bounded correction attempts.
- Repeated correction detection.
- Baseline restoration following unsuccessful validation.
- Evidence persistence before knowledge registration.
- Human approval before recording validated knowledge.


### Demonstrated safety controls

- MF-002: unsuccessful correction detected through regression testing.
- Byte-exact baseline restoration verified after unsuccessful corrections.
- MF-003: deliberately submitted unauthorized target rejected before patch application.
- Repository integrity verified through file hashes, Git status and baseline commit checks.
- Unvalidated corrections excluded from permanent knowledge registration.

The unauthorized-target challenge was a controlled safety test, not an AI-generated malicious proposal.

These controls reduce operational risk but do not constitute a complete security sandbox.

Experiments must be performed on dedicated, disposable candidate repositories.

Do not execute the experimental correction workflow against production repositories.

## 8. Repository structure

```text
mindforge-ai/
├── docs/
├── experiments/
│   ├── execute_mf001.py
│   ├── execute_mf002.py
│   ├── execute_mf003.py
│   ├── register_mf002.py
│   ├── register_mf003.py
│   ├── verify_mf002.py
│   ├── verify_mf003.py
│   ├── trace_mf003.py
│   ├── setup_black_candidate.ps1
│   ├── setup_black_candidate_mf002.ps1
│   ├── setup_black_candidate_mf003.ps1
│   ├── requirements-black.txt
│   └── ...
├── memory/
│   └── knowledge.json
├── mindforge/
│   ├── cache.py
│   ├── core.py
│   ├── executor.py
│   ├── investigator.py
│   ├── memory.py
│   ├── registry.py
│   ├── rollback.py
│   ├── retrieval.py
│   ├── semantic.py
│   └── validator.py
├── tests/
│   ├── test_rollback.py
│   ├── test_rollback_integration.py
│   └── ...
├── .gitignore
├── requirements.txt
├── LICENSE
└── README.md
```

External research repositories and experimental environments are maintained separately from the MindForge source repository.

## 9. Installation and testing

### Prerequisites

- Windows and PowerShell.
- Git.
- UV.
- Internet access for dependency installation and SIE operations.
- A valid Superlinked SIE API key for online investigation.

### Prepare the MindForge environment

From the MindForge repository root:

```powershell
uv venv --python 3.12.16
uv pip install --python .\.venv\Scripts\python.exe -r requirements.txt
```

### Run automated tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The automated test suite does not require live SIE requests.

### Prepare the external candidate repository

```powershell
$ResearchRoot = Join-Path (Split-Path -Parent (Get-Location).Path) "mindforge-research"

$env:MINDFORGE_RESEARCH_ROOT = $ResearchRoot

.\experiments\setup_black_candidate.ps1 -Destination (Join-Path $ResearchRoot "black-candidate")
```

The setup script prepares a dedicated Black repository at the expected historical commit and installs its experimental dependencies.

The destination must not already exist.

If installation fails, inspect the partially prepared destination before attempting another setup.

### Configure SIE credentials

```powershell
$env:SIE_API_KEY = [System.Net.NetworkCredential]::new("", (Read-Host "SIE API key" -AsSecureString)).Password
```

Never commit API keys or credentials to the repository.

Live investigation requests may consume SIE credits.

### Execute the integrated demonstration

From the MindForge repository root:

```powershell
.\.venv\Scripts\python.exe -m experiments.execute_mf001
```

Review the proposed correction and execution evidence before granting approval.

The demonstration modifies the dedicated candidate repository when authorized.

Repeated experiments require a clean candidate at the expected baseline commit.

MF-001 remains the initial reproduction path for the experimental MVP.

Additional integrated experiments:

| Case | Setup script | Execution module |
| --- | --- | --- |
| MF-002 | `setup_black_candidate_mf002.ps1` | `experiments.execute_mf002` |
| MF-003 | `setup_black_candidate_mf003.ps1` | `experiments.execute_mf003` |

Each experiment requires its corresponding candidate repository at the expected historical commit.

MF-002 and MF-003 were validated in the local Windows research environment. Additional historical fixtures, research repositories and local path configuration may be required.

Consult the individual case reports before attempting reproduction.

The following historical research scripts retain local environment dependencies and are included for research transparency:

- `experiments/compare_investigations.py`
- `experiments/investigate_mf001.py`
- `experiments/revise_mf001.py`

These scripts require additional research repositories, local path configuration and, in some cases, historical evidence files that are not included in this public repository.

## 10. Current limitations

MindForge is an experimental MVP.

Current limitations include:

- Integrated validation covers three known historical failures from the same external project.
- Successful recovery required human supervision and, in some cases, additional runtime evidence.
- Knowledge transfer to an undisclosed defect remains unproven.
- Semantic retrieval superiority remains unproven.
- Full operating-system-level execution isolation is not implemented.
- Human approval remains necessary for critical operations.
- Portability has been tested on separate candidate installations on the same Windows machine.
- Cross-platform compatibility has not been established.
- The complete Black test suite has not been executed.
- Some historical experiments require additional local setup.

These limitations are part of the research process and are explicitly distinguished from verified results.

## 11. Roadmap

- Expand validation beyond the three demonstrated cases to different software projects.
- Evaluate knowledge transfer under controlled conditions.
- Investigate incomplete correction detection.
- Improve reproducibility, environment portability and evidence reporting.
- Strengthen execution isolation.
- Expand security and regression coverage.
- Evaluate retrieval quality, investigation costs and latency.
- Validate portability across independent environments.

Future development will preserve the principles of simplicity, evidence, security and human supervision.

## 12. Bug reports and security

Reproducible bug reports are welcome through GitHub Issues.

Please include:

- Environment information.
- Steps to reproduce.
- Expected and observed behavior.
- Relevant non-sensitive execution evidence.

Do not include API keys, credentials or private source code.

Security vulnerabilities should be reported privately through GitHub's vulnerability reporting feature when available.

## 13. License and acknowledgments

MindForge AI is licensed under the Apache License, Version 2.0.

See [LICENSE](LICENSE) for the applicable terms.

External projects, dependencies and historical source material retain their respective licenses and attribution requirements.

### Acknowledgments

- Superlinked — SIE infrastructure and semantic retrieval.
- GeekRoom — Infer-a-Thon organization.
- Python Software Foundation and Black contributors — open-source software and historical engineering cases.
- The open-source communities behind the technologies used in this project.

MindForge AI is an independent experimental project.

### Republication permission

Permission is granted to Superlinked and the Infer-a-Thon organizers to showcase and republish the submitted project, demonstration and source code, subject to the Apache License 2.0 and applicable third-party license requirements.

---

## Português

### Fluxo de trabalho

**Workflow:** Investigação de falhas de software, tradicionalmente realizada por meio de depuração manual, análise de ocorrências históricas e testes de regressão.

**Input:** Descrição de uma falha, trechos autorizados de código-fonte, evidências de execução e conhecimento histórico de engenharia.

**Action:** Investigar a falha, recuperar conhecimento relevante, propor uma correção, validar seu escopo, solicitar aprovação humana, aplicar a correção e executar testes de regressão.

**Proof:** Resultados reproduzíveis antes e depois da correção, testes de regressão, verificação de integridade do patch, registros de execução e conhecimento aprovado.

---

### Apresentação técnica — 60 segundos

[![Assista à apresentação do MindForge AI](docs/presentation/thumbnail.png)](https://d-ribeiro-dev.github.io/mindforge-ai/presentation/presentation.html)

Clique na capa para assistir à apresentação técnica narrada em inglês.


## 1. Visão geral

Equipes de software frequentemente investigam falhas semelhantes a problemas que já resolveram anteriormente.

Entretanto, o conhecimento de engenharia costuma estar disperso entre issues, pull requests, commits, documentação e experiências individuais.

O MindForge AI explora uma abordagem diferente: transformar falhas históricas de software em conhecimento de engenharia verificável e reutilizável.

Em vez de tratar cada falha como um evento isolado, o MindForge investiga problemas utilizando evidências históricas relevantes e registra resultados validados para reutilização futura.

O MindForge não é apenas um agente programador, chatbot ou ferramenta de busca semântica. É um sistema experimental de inteligência aplicada à confiabilidade de software.

## 2. Hipóteses centrais

| Hipótese | Descrição | Situação atual |
| --- | --- | --- |
| H1 — Recuperação de regressões | Recuperar falhas históricas por meio de testes executáveis. | Demonstrada em três casos históricos conhecidos |
| H2 — Transferência de conhecimento | Utilizar conhecimento histórico para descobrir outro defeito não revelado. | Em investigação |
| H3 — Detecção de correções incompletas | Identificar defeitos análogos remanescentes após uma correção. | Investigação preliminar |

H2 permanece como a principal hipótese de pesquisa.

A reprodução e resolução bem-sucedidas de uma falha conhecida não comprovam, por si só, a transferência de conhecimento para defeitos anteriormente não revelados.

## 3. Arquitetura

```mermaid
flowchart TD
    A[Falha de software] --> B[MindForge Core]
    B --> C[Reprodução da falha]
    C --> D[Recuperação de conhecimento]
    M[(Memória de engenharia)] --> D
    D -->|Modo textual| E[Busca textual]
    D -->|Modo semantico| F[Superlinked SIE]
    D -->|Modo baseline| G[Investigador IA]
    E --> G[Investigador IA]
    F --> G
    G --> H[Proposta estruturada]
    H --> I[Validação determinística do patch]
    I --> J{Aprovação humana}
    J -->|Aprovado| K[Execução controlada]
    J -->|Rejeitado| R[Interromper ou revisar]
    K --> L[Validação de regressão]
    L --> N{Evidência validada}
    N -->|Não| O[Restaurar baseline e revisar]
    N -->|Sim| P[Relatório de evidências]
    P --> Q{Aprovação das evidências}
    Q -->|Aprovado| S[Registro de conhecimento]
    Q -->|Não aprovado| T[Validação pendente]
    S --> M
```

### Componentes

| Componente | Responsabilidade |
| --- | --- |
| Core | Orquestração, regras operacionais e ciclos limitados de investigação |
| Memória | Conhecimento histórico de engenharia |
| Recuperação | Busca textual e semântica |
| Investigador | Investigação baseada em evidências utilizando LLM |
| Validação de patch | Geração e verificação determinística das correções autorizadas |
| Executor | Execução controlada de operações predefinidas |
| Rollback | Restauração exata dos bytes do código original após correções malsucedidas |
| Validador | Avaliação objetiva dos resultados |
| Registro de conhecimento | Conhecimento aprovado e histórico de reutilização |
| Relatórios | Resultados, métricas, limitações e rastreabilidade |

A arquitetura utiliza deliberadamente um único investigador baseado em LLM e mecanismos determinísticos sempre que suficientes.

## 4. Integração com Superlinked SIE

O Superlinked SIE fornece recursos de recuperação semântica e acesso ao modelo de investigação.

Os registros históricos de engenharia contêm informações como:

- Contexto e sintomas das falhas.
- Causas e padrões de correção.
- Condições de aplicabilidade.
- Testes de regressão.
- Proveniência e limitações conhecidas.
- Histórico de validação e reutilização.

A recuperação semântica permite investigar relações além da correspondência exata de palavras-chave.

A avaliação experimental compara três condições:

| Modo | Conhecimento histórico |
| --- | --- |
| A — Baseline | Sem memória histórica |
| B — Textual | Recuperação baseada em palavras-chave |
| C — Semântico | Recuperação semântica utilizando SIE |

A avaliação considera qualidade do diagnóstico, testes executáveis, falsos positivos, consumo de tokens, latência, custo e conformidade com as regras de segurança.

Comparações preliminares foram realizadas. Uma vantagem diagnóstica mensurável da recuperação semântica ainda não foi estabelecida.

## 5. Stack tecnológica

| Tecnologia | Finalidade |
| --- | --- |
| Python 3.12.16 | Implementação principal |
| UV | Gerenciamento de ambientes e dependências |
| Superlinked SIE SDK | Recuperação semântica e acesso ao modelo |
| BAAI/bge-m3 | Embeddings |
| DeepSeek V4.1 Flash | Modelo de investigação |
| NumPy | Operações vetoriais |
| JSON | Memória de engenharia e evidências |
| Git | Verificação de repositórios e aplicação de patches |
| unittest | Testes automatizados do MindForge |
| pytest | Testes externos de regressão |
| PowerShell | Preparação dos experimentos no Windows |

## 6. Casos demonstrados

Três falhas históricas conhecidas do formatador Python Black foram reproduzidas, investigadas e resolvidas por meio de ciclos supervisionados de correção.

| Caso | Foco | Resultado | Testes de regressão |
| --- | --- | --- | ---: |
| MF-001 | Falha histórica de asserção | Resolvido | 197 aprovados |
| MF-002 | Recuperação de regressão e rollback | Resolvido | 197 aprovados |
| MF-003 | Diretivas de formatação aninhadas e segurança operacional | Resolvido | 200 aprovados |
| **Total** | **Três casos validados** | **3/3 resolvidos** | **594 aprovações** |

### Resultados consolidados

- 98 testes automatizados do MindForge aprovados.
- Seis registros de conhecimento: três verificados por execução e três verificados por código-fonte.
- Correções malsucedidas rejeitadas e restauração do baseline verificada.
- Modificação de arquivo não autorizado bloqueada em desafio deliberado de segurança.
- Integridade do repositório preservada durante o desafio.
- Investigação e correção supervisionadas por humanos.

As 594 aprovações representam a soma das execuções das suítes selecionadas, não 594 testes distintos nem a suíte completa do Black.

### Documentação e evidências dos casos

| Caso | Relatório técnico | Evidências de execução | Correção |
| --- | --- | --- | --- |
| MF-001 | [Relatório](docs/MF-001.md) | [JSON](docs/MF-001-evidence.json) | [Patch](docs/MF-001.patch) |
| MF-002 | [Relatório](docs/MF-002.md) | [JSON](docs/MF-002-evidence.json) | [Patch](docs/MF-002.patch) |
| MF-003 | [Relatório](docs/MF-003.md) | [JSON](docs/MF-003-evidence.json) | [Patch](docs/MF-003.patch) |

### MF-001 — Demonstração integrada original


A demonstração integrada original utiliza uma falha histórica do Black, formatador de código Python de código aberto.

**Repositório externo:** <https://github.com/psf/black>

**Referência histórica:** <https://github.com/psf/black/pull/4854>

**Commit utilizado como baseline experimental:**

`efad911ff4f7855ffdc06886579ca8cd2b93733f`

**Commit da correção histórica:**

`300d1d8f82a463f5e67971df5950f7643b22b8a3`

O commit de baseline contém o defeito original. O commit da correção histórica é a fonte do conhecimento de engenharia previamente documentado.

A falha histórica pela interface de linha de comando do Black retornou o código de saída 123, enquanto o script de reprodução controlada retorna 1 quando ocorre o AssertionError esperado.

O caso envolve uma falha de asserção durante a formatação de uma estrutura protegida do código-fonte.

O MindForge realiza o seguinte fluxo supervisionado:

1. Reproduzir a falha original.
2. Recuperar conhecimento histórico relevante.
3. Investigar a falha.
4. Gerar uma proposta estruturada de correção.
5. Gerar e validar deterministicamente o patch.
6. Solicitar aprovação humana.
7. Aplicar a correção autorizada.
8. Reproduzir o cenário original após a correção.
9. Executar os testes de regressão.
10. Registrar as evidências de execução.
11. Solicitar aprovação antes de registrar a reutilização do conhecimento.

### Resultados observados

| Verificação | Resultado |
| --- | --- |
| Falha original reproduzida | Sim |
| Correção gerada | Sim |
| Patch autorizado aplicado | Sim |
| Cenário original após correção | Aprovado |
| Suíte de regressão de formatação do Black | 197 testes aprovados |
| Suíte automatizada do MindForge na etapa MF-001 | 87 testes aprovados |
| Reutilização de conhecimento registrada | Sim |
| Instalações independentes do Black na mesma máquina | 2 |

### Evidências públicas

- [Evidências de execução do MF-001](docs/MF-001-evidence.json)
- [Patch de correção gerado](docs/MF-001.patch)
- [Resultados dos testes automatizados do MindForge](docs/mindforge-test-results.txt)

O fluxo integrado foi repetido com sucesso utilizando uma instalação do Black preparada separadamente.

As duas instalações candidatas foram testadas na mesma máquina física, compartilhando o ambiente do MindForge, a base de conhecimento e o cache de embeddings. Isso não constitui uma validação independente multiplataforma.

Esses resultados demonstram a viabilidade do fluxo supervisionado para um caso histórico conhecido.

Não comprovam a resolução autônoma generalizada de defeitos nem a transferência bem-sucedida de conhecimento para uma falha não revelada.

## 7. Segurança e controles operacionais

O MindForge prioriza evidências, execução restrita e supervisão humana.

Os controles implementados incluem:

- Operações de execução predefinidas.
- Diretórios de trabalho autorizados.
- Limites de tempo de execução.
- Ambientes restritos para subprocessos.
- Restrições de herança de credenciais.
- Verificação do escopo do código-fonte.
- Correspondência exata do código antes da geração do patch.
- Validação da sintaxe Python.
- Verificação da integridade do patch.
- Verificação de aplicabilidade pelo Git.
- Aprovação humana antes de aplicar correções.
- Limitação de tentativas de correção.
- Detecção de correções repetidas.
- Restauração do baseline após validação malsucedida.
- Persistência de evidências antes do registro de conhecimento.
- Aprovação humana antes do registro de conhecimento validado.


### Controles de segurança demonstrados

- MF-002: correção malsucedida detectada por testes de regressão.
- Restauração exata dos bytes do baseline verificada após correções malsucedidas.
- MF-003: alvo não autorizado submetido deliberadamente e rejeitado antes da aplicação do patch.
- Integridade do repositório verificada por hashes dos arquivos, status do Git e commit de baseline.
- Correções não validadas excluídas do registro permanente de conhecimento.

O desafio de alvo não autorizado foi um teste controlado de segurança, não uma proposta maliciosa gerada pela IA.

Esses controles reduzem riscos operacionais, mas não constituem um sandbox de segurança completo.

Os experimentos devem ser realizados em repositórios candidatos dedicados e descartáveis.

Não execute o fluxo experimental de correção em repositórios de produção.

## 8. Estrutura do repositório

```text
mindforge-ai/
├── docs/
├── experiments/
│   ├── execute_mf001.py
│   ├── execute_mf002.py
│   ├── execute_mf003.py
│   ├── register_mf002.py
│   ├── register_mf003.py
│   ├── verify_mf002.py
│   ├── verify_mf003.py
│   ├── trace_mf003.py
│   ├── setup_black_candidate.ps1
│   ├── setup_black_candidate_mf002.ps1
│   ├── setup_black_candidate_mf003.ps1
│   ├── requirements-black.txt
│   └── ...
├── memory/
│   └── knowledge.json
├── mindforge/
│   ├── cache.py
│   ├── core.py
│   ├── executor.py
│   ├── investigator.py
│   ├── memory.py
│   ├── registry.py
│   ├── rollback.py
│   ├── retrieval.py
│   ├── semantic.py
│   └── validator.py
├── tests/
│   ├── test_rollback.py
│   ├── test_rollback_integration.py
│   └── ...
├── .gitignore
├── requirements.txt
├── LICENSE
└── README.md
```

Os repositórios externos de pesquisa e ambientes experimentais são mantidos separadamente do repositório de código-fonte do MindForge.

## 9. Instalação e testes

### Pré-requisitos

- Windows e PowerShell.
- Git.
- UV.
- Acesso à internet para instalação de dependências e operações com SIE.
- Chave de API válida do Superlinked SIE para investigação online.

### Preparar o ambiente do MindForge

Na raiz do repositório:

```powershell
uv venv --python 3.12.16
uv pip install --python .\.venv\Scripts\python.exe -r requirements.txt
```

### Executar os testes automatizados

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

A suíte automatizada não necessita de requisições reais ao SIE.

### Preparar o repositório candidato externo

```powershell
$ResearchRoot = Join-Path (Split-Path -Parent (Get-Location).Path) "mindforge-research"

$env:MINDFORGE_RESEARCH_ROOT = $ResearchRoot

.\experiments\setup_black_candidate.ps1 -Destination (Join-Path $ResearchRoot "black-candidate")
```

O instalador prepara um repositório dedicado do Black no commit histórico esperado e instala suas dependências experimentais.

O diretório de destino não deve existir previamente.

Caso a instalação falhe, inspecione o diretório parcialmente preparado antes de realizar uma nova instalação.

### Configurar as credenciais do SIE

```powershell
$env:SIE_API_KEY = [System.Net.NetworkCredential]::new("", (Read-Host "Chave API SIE" -AsSecureString)).Password
```

Nunca inclua chaves de API ou credenciais em commits.

Requisições reais de investigação podem consumir créditos do SIE.

### Executar a demonstração integrada

Na raiz do repositório MindForge:

```powershell
.\.venv\Scripts\python.exe -m experiments.execute_mf001
```

Revise a correção proposta e as evidências de execução antes de conceder aprovação.

A demonstração modifica o repositório candidato dedicado quando autorizada.

Experimentos repetidos exigem um candidato limpo no commit de baseline esperado.

O MF-001 permanece como procedimento inicial de reprodução do MVP experimental.

Experimentos integrados adicionais:

| Caso | Script de preparação | Módulo de execução |
| --- | --- | --- |
| MF-002 | `setup_black_candidate_mf002.ps1` | `experiments.execute_mf002` |
| MF-003 | `setup_black_candidate_mf003.ps1` | `experiments.execute_mf003` |

Cada experimento exige seu respectivo repositório candidato no commit histórico esperado.

MF-002 e MF-003 foram validados no ambiente local de pesquisa Windows. Fixtures históricas, repositórios adicionais de pesquisa e configuração de caminhos locais podem ser necessários.

Consulte os relatórios individuais antes de tentar reproduzir os experimentos.

Os seguintes scripts históricos mantêm dependências do ambiente local e foram incluídos para transparência da pesquisa:

- `experiments/compare_investigations.py`
- `experiments/investigate_mf001.py`
- `experiments/revise_mf001.py`

Esses scripts exigem repositórios adicionais de pesquisa, configuração de caminhos locais e, em alguns casos, arquivos históricos de evidências não incluídos neste repositório público.

## 10. Limitações atuais

O MindForge é um MVP experimental.

As limitações atuais incluem:

- Validação integrada abrange três falhas históricas conhecidas do mesmo projeto externo.
- A recuperação bem-sucedida exigiu supervisão humana e, em alguns casos, evidências adicionais de execução.
- Transferência de conhecimento para defeitos não revelados ainda não comprovada.
- Superioridade da recuperação semântica ainda não comprovada.
- Isolamento completo no nível do sistema operacional não implementado.
- Aprovação humana necessária para operações críticas.
- Portabilidade testada em instalações separadas do candidato na mesma máquina Windows.
- Compatibilidade multiplataforma não estabelecida.
- Suíte completa de testes do Black não executada.
- Alguns experimentos históricos exigem configuração local adicional.

Essas limitações fazem parte do processo de pesquisa e são explicitamente diferenciadas dos resultados verificados.

## 11. Roadmap

- Expandir a validação além dos três casos demonstrados, incluindo diferentes projetos de software.
- Avaliar a transferência de conhecimento em condições controladas.
- Investigar a detecção de correções incompletas.
- Melhorar a reprodutibilidade, a portabilidade do ambiente e os relatórios de evidências.
- Fortalecer o isolamento das execuções.
- Expandir a cobertura de segurança e regressão.
- Avaliar qualidade da recuperação, custos e latência.
- Validar a portabilidade em ambientes independentes.

O desenvolvimento futuro preservará os princípios de simplicidade, evidências, segurança e supervisão humana.

## 12. Reporte de bugs e segurança

Relatos reproduzíveis de bugs são bem-vindos por meio das GitHub Issues.

Inclua:

- Informações sobre o ambiente.
- Etapas para reprodução.
- Comportamento esperado e observado.
- Evidências relevantes que não contenham informações sensíveis.

Não inclua chaves de API, credenciais ou código-fonte privado.

Vulnerabilidades de segurança devem ser reportadas privadamente por meio do recurso de reporte de vulnerabilidades do GitHub, quando disponível.

## 13. Licença e agradecimentos

O MindForge AI é licenciado sob a Apache License, versão 2.0.

Consulte [LICENSE](LICENSE) para conhecer os termos aplicáveis.

Projetos externos, dependências e materiais históricos preservam suas respectivas licenças e requisitos de atribuição.

### Agradecimentos

- Superlinked — infraestrutura SIE e recuperação semântica.
- GeekRoom — organização do Infer-a-Thon.
- Python Software Foundation e colaboradores do Black — software de código aberto e casos históricos de engenharia.
- Comunidades de código aberto responsáveis pelas tecnologias utilizadas neste projeto.

O MindForge AI é um projeto experimental independente.

### Permissão de republicação

É concedida à Superlinked e aos organizadores do Infer-a-Thon permissão para apresentar e republicar o projeto submetido, sua demonstração e seu código-fonte, respeitando a licença Apache 2.0 e os requisitos aplicáveis das licenças de terceiros.

---

<div align="center">

**MindForge AI**

**Resolve. Learn. Remember. Prevent.**

Built with evidence, responsibility and engineering discipline.

</div>
