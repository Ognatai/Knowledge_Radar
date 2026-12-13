---
title_en: Codex
title_de: Codex
entity_type: Technology
aliases:
- OpenAI Codex
- Codex CLI
- Codex Cloud
- Codex Web
sources:
- https://github.com/openai/codex
- https://openai.com/index/introducing-codex/
- https://openai.com/index/unrolling-the-codex-agent-loop/
- https://openai.com/index/harness-engineering/
- https://learn.chatgpt.com/docs/agent-approvals-security
- https://learn.chatgpt.com/docs/sandboxing
- https://learn.chatgpt.com/docs/agent-configuration/agents-md
- https://arxiv.org/abs/2107.03374
- https://arxiv.org/abs/2612.05213
---

## EN

> **Note:** LLM-generated summary based on the listed sources; it may be incomplete, outdated or wrong.

### TL;DR
Codex is [[openai|OpenAI]]'s coding agent. At OpenAI the name covers a suite of software agents, including Codex CLI, Codex Cloud and the Codex extension for VS Code, which share one harness that provides the agent loop and execution logic (Bolin, 2026). The CLI is open source under the Apache 2.0 licence and runs locally on a developer's computer; Codex is also available in code editors, as a desktop app and as the cloud-based agent Codex Web (Codex repository). OpenAI launched the cloud agent as a research preview on 16 May 2025: it works on many tasks in parallel, each in its own sandbox preloaded with the repository (OpenAI, 2025). The name is older: in 2021 Codex was a [[gpt|GPT]] model fine-tuned on public code from GitHub, introduced together with the [[humaneval|HumanEval]] benchmark (Chen et al., 2021).

### Core concepts

#### The agent loop
The agent turns the user's input into a prompt and sends it to the model. The model either gives a final answer or requests a tool call, such as running a shell command. The agent runs the tool, appends its output to the prompt and queries the model again, until the model returns a message for the user, which ends the turn (Bolin, 2026). Codex CLI sends these requests to OpenAI's Responses API. The endpoint is configurable, so Codex can also run OpenAI's open model gpt-oss locally through Ollama or LM Studio, or use the API through a cloud provider such as Azure (Bolin, 2026). Because a single turn can contain hundreds of tool calls, managing the [[context-window|context window]] is one of the agent's tasks (Bolin, 2026). This is the pattern of [[agentic-ai|agentic AI]], and the harness around the model is the subject of [[harness-engineering|harness engineering]].

#### What goes into the prompt
Before the user's message, Codex adds several items to the prompt (Bolin, 2026):
- model-specific base instructions, bundled with the CLI;
- the tool definitions: Codex's own tools, tools of the Responses API and tools the user connects through [[mcp-and-related-protocols|MCP]] servers;
- a description of the sandbox, which applies only to Codex's own shell tool; MCP tools are not sandboxed by Codex and have to enforce their own guardrails;
- optional developer instructions from the configuration file;
- user instructions from AGENTS.md files and the metadata of configured [[agent-skills|skills]];
- the current working directory and the user's shell.

Each new request repeats the whole conversation, so the old prompt is an exact prefix of the new one and prompt caching can reuse earlier computation. Without cache hits, the amount of data sent grows quadratically over a conversation. Changing the tools, the model, the sandbox settings or the working directory mid-conversation causes cache misses, so Codex appends a message about the change instead of editing earlier items. Codex does not use the API's option to refer to a response stored on the server, to keep every request stateless and to support customers who opted into zero data retention. Once the conversation passes a token threshold, Codex replaces it with a shorter, compacted version (Bolin, 2026).

#### AGENTS.md
Codex reads AGENTS.md files before it starts working. It first reads a global file in the Codex home directory, then walks from the project root, usually the Git root, down to the current directory and takes at most one file per directory; an AGENTS.override.md takes precedence over an AGENTS.md in the same directory. The files are concatenated from the root down, so instructions closer to the working directory come later and override earlier ones. Codex stops adding files at 32 KiB by default (Codex documentation). The cloud agent launched with the same mechanism: AGENTS.md files tell Codex how to navigate the codebase, which commands run the tests and which project conventions to follow (OpenAI, 2025). Choosing what goes into such files is part of [[context-engineering|context engineering]].

#### Sandbox and approvals
Two controls work together (Codex documentation):
- **Sandbox mode** sets what Codex can do technically when it runs model-generated commands, for example where it can write and whether it can reach the network. Locally it is enforced by the operating system: Seatbelt on macOS, bubblewrap on Linux and WSL2, and a native sandbox on Windows. The sandbox also applies to commands Codex spawns, such as [[git|Git]], package managers or test runners.
- **Approval policy** sets when Codex must stop and ask before acting, for example to leave the sandbox or use the network.

In the cloud, tasks run in isolated containers managed by OpenAI. In the original cloud setup, a setup phase with network access installs dependencies, the agent phase runs offline unless internet access is enabled, and secrets are removed before the agent phase starts (Codex documentation).

#### Origin and variants
Chen et al. (2021) introduced Codex as a GPT language model fine-tuned on publicly available code from GitHub; a separate production version powered GitHub Copilot. On HumanEval, Codex solved 28.8% of the problems with one sample, against 0% for GPT-3 and 11.4% for GPT-J, and 70.2% when 100 samples were drawn per problem. Its weaknesses were docstrings that describe long chains of operations and binding operations to the right variables (Chen et al., 2021).

The cloud agent that OpenAI presented as a research preview on 16 May 2025 ran on codex-1, a version of OpenAI o3 optimised for software engineering and trained with [[reinforcement-learning|reinforcement learning]] on real-world coding tasks. Codex was trained to refuse requests aimed at developing malware while supporting legitimate tasks that use similar techniques, such as low-level kernel engineering. The same announcement released codex-mini, a version of o4-mini for Codex CLI, which OpenAI had launched in April 2025 as a lightweight open-source agent for the terminal (OpenAI, 2025). OpenAI now marks the launch post as outdated.

### Common usage

#### Delegating tasks to the cloud agent
At launch, tasks were assigned through the ChatGPT sidebar, either as a coding task or as a question about the codebase. Each task ran in its own isolated environment with the repository, could read and edit files and run tests, linters and type checkers, and typically took 1 to 30 minutes. Codex then committed its changes and cited terminal logs and test outputs as evidence for each step; users could request revisions, open a GitHub pull request or take the changes into their local environment. At launch, the agent had no internet access while working (OpenAI, 2025). OpenAI engineers used it mostly to offload repetitive, well-scoped tasks such as [[refactoring|refactoring]], renaming and writing tests, and also for scaffolding new features, fixing bugs and drafting documentation (OpenAI, 2025).

#### Working locally in the terminal or editor
By default, network access is off and write access is limited to the current workspace. In the "Auto" preset, Codex reads files, makes edits and runs commands in the working directory on its own, and asks before editing files outside the workspace or running commands that need the network; for chatting or planning without changes, it can be switched to read-only mode. Tool calls of apps or MCP servers that declare themselves destructive always need approval (Codex documentation). Each turn ends with a message from Codex, after which the user continues the conversation (Bolin, 2026).

### When to use it
- Well-scoped tasks that can be delegated: early testers were advised to hand such tasks to several agents at the same time and to experiment with different kinds of tasks and prompts (OpenAI, 2025).
- Interactive work in the terminal or editor, where the sandbox lets routine commands run without asking for every step (Codex documentation).
- Long tasks: in OpenAI's own project, single Codex runs regularly worked on one task for more than six hours (Lopopolo, 2026).
- Analysing binaries: Schmidt et al. (2026) used GPT 5.5 through Codex, connected to the decompilers Ghidra and Binary Ninja via MCP, to recover source code from obfuscated programs ([[reverse-engineering|reverse engineering]]).

### Strengths and limitations

**Strengths**
- The sandbox reduces approval fatigue: within the boundary the user has approved, Codex can read, edit and run routine commands without asking each time (Codex documentation).
- The cloud agent cites terminal logs and test results and reports uncertainty or failing tests, so users can check its work (OpenAI, 2025).
- The CLI is open source, and the model endpoint is configurable, including a local open model (Codex repository; Bolin, 2026).
- Project knowledge can be kept in AGENTS.md files and skills; Claude Code and Codex use the same SKILL.md format ([[agent-skills|Agent Skills]]).

**Limitations**
- OpenAI states that users still have to review and validate all agent-generated code before integrating and running it (OpenAI, 2025).
- MCP tools are outside Codex's sandbox and have to provide their own guardrails (Bolin, 2026).
- Efficiency depends on prompt caching; changing tools, model or sandbox settings mid-conversation causes cache misses (Bolin, 2026).
- Codex copies patterns that already exist in a repository, including poor ones, so the codebase drifts unless it is cleaned up regularly (Lopopolo, 2026).
- OpenAI's results with fully agent-written code depend on the structure and tooling of that repository and should not be assumed to carry over without similar investment (Lopopolo, 2026).

### Comparison

| | Codex model (2021) | Codex cloud agent (2025) | Codex CLI and harness (2026) |
|---|---|---|---|
| What it is | GPT model fine-tuned on public GitHub code (Chen et al., 2021) | Agent on codex-1, a version of o3 optimised for software engineering (OpenAI, 2025) | Open-source local agent; its harness underlies all Codex products (Bolin, 2026) |
| Where it runs | A separate production version powered GitHub Copilot (Chen et al., 2021) | Isolated cloud container per task (OpenAI, 2025) | Developer's machine inside an OS sandbox (Codex documentation) |
| Interaction | Completes code from a prompt or docstring (Chen et al., 2021) | Tasks delegated asynchronously; results as commits or pull requests (OpenAI, 2025) | Conversation in terminal or editor, with approvals (Codex documentation) |

### In practice
Lopopolo (2026) describes an OpenAI team that built and shipped an internal product without writing any code by hand. Starting from an empty repository in late August 2025, the repository reached about a million lines of code in five months. Roughly 1,500 pull requests were merged, driven first by three and later by seven engineers, about 3.5 pull requests per engineer per day. The team estimates it needed about a tenth of the time of writing the code by hand; these are the team's own figures. Codex wrote everything, including tests, CI configuration, documentation and the AGENTS.md itself. The engineers' job became designing the environment: when Codex failed, they asked which capability was missing and had Codex build it (Lopopolo, 2026). Lessons from the report:
- A single large AGENTS.md failed. It crowded out the task, made everything look equally important and went stale quickly. A short AGENTS.md of about 100 lines now works as a table of contents that points to a structured docs/ directory (Lopopolo, 2026).
- Knowledge that the agent cannot reach in the repository, such as chat threads or documents elsewhere, does not exist for it (Lopopolo, 2026).
- Architecture rules and "taste" are enforced mechanically, with custom linters and structural tests whose error messages tell the agent how to fix the problem (Lopopolo, 2026).
- Cleaning up "AI slop" by hand every Friday did not scale. Recurring Codex tasks now look for deviations from a set of "golden principles" and open small refactoring pull requests (Lopopolo, 2026).

The report presents this as a working practice, not a proven method; how such a codebase holds up over years is still open (Lopopolo, 2026). The general practice is covered in [[harness-engineering|harness engineering]] and [[vibe-coding|vibe coding]].

### Key takeaway
Codex started in 2021 as a GPT model for code and is now OpenAI's coding agent, available as a CLI, an editor extension, a desktop app and a cloud service. Its core is an agent loop with an OS-enforced sandbox, approval rules and AGENTS.md instructions, and it works best in repositories that give it clear structure, tests and documentation.

### Sources

- Bolin, M. (2026). *Unrolling the Codex agent loop.* OpenAI, 23 January 2026. [openai.com](https://openai.com/index/unrolling-the-codex-agent-loop/)
- Chen, M. et al. (2021). *Evaluating Large Language Models Trained on Code.* [arXiv:2107.03374](https://arxiv.org/abs/2107.03374)
- Codex documentation. *Agent approvals & security*; *Sandbox*; *Custom instructions with AGENTS.md.* OpenAI. [Approvals & security](https://learn.chatgpt.com/docs/agent-approvals-security), [Sandbox](https://learn.chatgpt.com/docs/sandboxing), [AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
- Codex repository. *openai/codex.* GitHub. [github.com](https://github.com/openai/codex)
- Lopopolo, R. (2026). *Harness engineering: leveraging Codex in an agent-first world.* OpenAI, 11 February 2026. [openai.com](https://openai.com/index/harness-engineering/)
- OpenAI (2025). *Introducing Codex.* 16 May 2025. [openai.com](https://openai.com/index/introducing-codex/)
- Schmidt, D., Felbauer, P., Gegenhuber, G., König, P., Raubitzek, S., Goldenits, G. & Schrittwieser, S. (2026). *From Binary to Source Code: Measuring LLMs Reverse Engineering Capabilities on Obfuscated Binaries.* [arXiv:2612.05213](https://arxiv.org/abs/2612.05213)

## DE

> **Hinweis:** LLM-generierte Zusammenfassung auf Grundlage der angegebenen Quellen; sie kann unvollständig, veraltet oder falsch sein.

### TL;DR
Codex ist der Programmieragent von [[openai|OpenAI]]. Bei OpenAI umfasst der Name eine Reihe von Softwareagenten, darunter Codex CLI, Codex Cloud und die Codex-Erweiterung für VS Code, die sich einen Harness teilen, der die Agentenschleife und die Ausführungslogik bereitstellt (Bolin, 2026). Die CLI ist quelloffen unter der Apache-2.0-Lizenz und läuft lokal auf dem Rechner der Entwickler; Codex gibt es außerdem in Code-Editoren, als Desktop-App und als cloudbasierten Agenten Codex Web (Codex-Repository). OpenAI stellte den Cloud-Agenten am 16. Mai 2025 als Research Preview vor: Er bearbeitet viele Aufgaben parallel, jede in einer eigenen Sandbox, in die das Repository vorab geladen ist (OpenAI, 2025). Der Name ist älter: 2021 war Codex ein [[gpt|GPT]]-Modell, feinabgestimmt auf öffentlichem Code von GitHub und zusammen mit dem Benchmark [[humaneval|HumanEval]] vorgestellt (Chen et al., 2021).

### Kernkonzepte

#### Die Agentenschleife
Der Agent macht aus der Eingabe einen Prompt und schickt ihn an das Modell. Das Modell gibt entweder eine endgültige Antwort oder fordert einen Werkzeugaufruf an, etwa einen Shell-Befehl. Der Agent führt das Werkzeug aus, hängt dessen Ausgabe an den Prompt an und fragt das Modell erneut, bis das Modell eine Nachricht an die Nutzenden zurückgibt, die den Durchgang beendet (Bolin, 2026). Codex CLI schickt diese Anfragen an die Responses API von OpenAI. Der Endpunkt ist konfigurierbar, sodass Codex auch OpenAIs offenes Modell gpt-oss lokal über Ollama oder LM Studio nutzen oder die API über einen Cloud-Anbieter wie Azure ansprechen kann (Bolin, 2026). Weil ein einzelner Durchgang Hunderte Werkzeugaufrufe enthalten kann, gehört die Verwaltung des [[context-window|Kontextfensters]] zu den Aufgaben des Agenten (Bolin, 2026). Das ist das Muster von [[agentic-ai|Agentic AI]]; den Harness um das Modell behandelt [[harness-engineering|Harness Engineering]].

#### Was in den Prompt kommt
Vor der Nachricht der Nutzenden fügt Codex mehrere Elemente in den Prompt ein (Bolin, 2026):
- modellspezifische Basisanweisungen, die mit der CLI ausgeliefert werden;
- die Werkzeugdefinitionen: Codex' eigene Werkzeuge, Werkzeuge der Responses API und Werkzeuge, die über [[mcp-and-related-protocols|MCP]]-Server angebunden sind;
- eine Beschreibung der Sandbox, die nur für das eigene Shell-Werkzeug von Codex gilt; MCP-Werkzeuge sandboxt Codex nicht, sie müssen eigene Schutzmechanismen durchsetzen;
- optionale Entwickleranweisungen aus der Konfigurationsdatei;
- Anweisungen aus AGENTS.md-Dateien und die Metadaten konfigurierter [[agent-skills|Skills]];
- das aktuelle Arbeitsverzeichnis und die Shell.

Jede neue Anfrage wiederholt das ganze Gespräch, sodass der alte Prompt ein exaktes Präfix des neuen ist und Prompt Caching frühere Berechnungen wiederverwenden kann. Ohne Cache-Treffer wächst die übertragene Datenmenge über ein Gespräch quadratisch. Werden Werkzeuge, Modell, Sandbox-Einstellungen oder Arbeitsverzeichnis mitten im Gespräch geändert, verfehlt die Anfrage den Cache; Codex hängt deshalb eine Nachricht über die Änderung an, statt frühere Elemente zu ändern. Codex nutzt die Möglichkeit der API nicht, auf eine auf dem Server gespeicherte Antwort zu verweisen, damit jede Anfrage zustandslos bleibt und Kundschaft mit Zero Data Retention unterstützt wird. Überschreitet das Gespräch eine Token-Schwelle, ersetzt Codex es durch eine kürzere, verdichtete Fassung (Bolin, 2026).

#### AGENTS.md
Codex liest AGENTS.md-Dateien, bevor es mit der Arbeit beginnt. Zuerst liest es eine globale Datei im Codex-Home-Verzeichnis, dann geht es vom Projektwurzelverzeichnis, meist der Git-Wurzel, bis zum aktuellen Verzeichnis und nimmt höchstens eine Datei je Verzeichnis; eine AGENTS.override.md hat Vorrang vor einer AGENTS.md im selben Verzeichnis. Die Dateien werden von der Wurzel abwärts aneinandergehängt, sodass Anweisungen näher am Arbeitsverzeichnis später stehen und frühere überschreiben. Standardmäßig hört Codex bei 32 KiB auf, weitere Dateien hinzuzufügen (Codex-Dokumentation). Der Cloud-Agent startete mit demselben Mechanismus: AGENTS.md-Dateien sagen Codex, wie es sich in der Codebasis zurechtfindet, mit welchen Befehlen die Tests laufen und welche Projektkonventionen gelten (OpenAI, 2025). Was in solche Dateien gehört, ist Teil von [[context-engineering|Context Engineering]].

#### Sandbox und Freigaben
Zwei Kontrollen wirken zusammen (Codex-Dokumentation):
- **Sandbox-Modus** legt fest, was Codex technisch tun kann, wenn es vom Modell erzeugte Befehle ausführt, etwa wohin es schreiben darf und ob es ins Netz kommt. Lokal setzt das Betriebssystem ihn durch: Seatbelt unter macOS, bubblewrap unter Linux und WSL2 und eine native Sandbox unter Windows. Die Sandbox gilt auch für Befehle, die Codex startet, etwa [[git|Git]], Paketmanager oder Testläufe.
- **Freigaberichtlinie** legt fest, wann Codex anhalten und fragen muss, bevor es handelt, etwa um die Sandbox zu verlassen oder das Netz zu nutzen.

In der Cloud laufen Aufgaben in isolierten, von OpenAI verwalteten Containern. Im ursprünglichen Cloud-Aufbau installiert eine Setup-Phase mit Netzzugang die Abhängigkeiten, die Agentenphase läuft offline, sofern kein Internetzugang aktiviert ist, und Secrets werden vor Beginn der Agentenphase entfernt (Codex-Dokumentation).

#### Herkunft und Varianten
Chen et al. (2021) stellten Codex als GPT-Sprachmodell vor, das auf öffentlich verfügbarem Code von GitHub feinabgestimmt war; eine eigene Produktionsversion trieb GitHub Copilot an. Auf HumanEval löste Codex 28,8 % der Aufgaben mit einer Stichprobe, GPT-3 0 % und GPT-J 11,4 %, und 70,2 %, wenn je Aufgabe 100 Stichproben gezogen wurden. Schwächen zeigte es bei Docstrings, die lange Ketten von Operationen beschreiben, und beim Zuordnen von Operationen zu den richtigen Variablen (Chen et al., 2021).

Der Cloud-Agent, den OpenAI am 16. Mai 2025 als Research Preview vorstellte, lief auf codex-1, einer für Softwareentwicklung optimierten Version von OpenAI o3, die mit [[reinforcement-learning|Reinforcement Learning]] auf realen Programmieraufgaben trainiert wurde. Codex wurde darauf trainiert, Anfragen zur Entwicklung von Schadsoftware abzulehnen und legitime Aufgaben mit ähnlichen Techniken, etwa Low-Level-Kernel-Entwicklung, weiter zu unterstützen. Mit derselben Ankündigung erschien codex-mini, eine Version von o4-mini für Codex CLI, das OpenAI im April 2025 als schlanken Open-Source-Agenten für das Terminal veröffentlicht hatte (OpenAI, 2025). OpenAI kennzeichnet den Ankündigungsbeitrag inzwischen als veraltet.

### Typische Verwendung

#### Aufgaben an den Cloud-Agenten übergeben
Beim Start wurden Aufgaben über die Seitenleiste von ChatGPT vergeben, entweder als Programmieraufgabe oder als Frage zur Codebasis. Jede Aufgabe lief in einer eigenen isolierten Umgebung mit dem Repository, konnte Dateien lesen und bearbeiten sowie Tests, Linter und Typprüfungen ausführen und dauerte meist 1 bis 30 Minuten. Danach committete Codex seine Änderungen und belegte jeden Schritt mit Terminal-Logs und Testausgaben; die Nutzenden konnten Überarbeitungen anfordern, einen GitHub-Pull-Request öffnen oder die Änderungen in ihre lokale Umgebung übernehmen. Beim Start hatte der Agent während der Arbeit keinen Internetzugang (OpenAI, 2025). Engineers bei OpenAI nutzten ihn vor allem, um wiederkehrende, klar umrissene Aufgaben wie [[refactoring|Refactoring]], Umbenennen und Tests schreiben abzugeben, außerdem für Gerüste neuer Funktionen, Fehlerbehebung und Dokumentationsentwürfe (OpenAI, 2025).

#### Lokal im Terminal oder Editor arbeiten
Standardmäßig ist der Netzzugang aus und Schreibzugriff auf den aktuellen Arbeitsbereich beschränkt. In der Voreinstellung „Auto“ liest Codex Dateien, bearbeitet sie und führt Befehle im Arbeitsverzeichnis selbstständig aus und fragt, bevor es Dateien außerhalb des Arbeitsbereichs ändert oder Befehle mit Netzzugriff ausführt; zum Besprechen oder Planen ohne Änderungen lässt es sich in einen reinen Lesemodus schalten. Werkzeugaufrufe von Apps oder MCP-Servern, die sich als destruktiv kennzeichnen, brauchen immer eine Freigabe (Codex-Dokumentation). Jeder Durchgang endet mit einer Nachricht von Codex, danach setzen die Nutzenden das Gespräch fort (Bolin, 2026).

### Wann einsetzen
- Klar umrissene Aufgaben, die sich abgeben lassen: Frühen Testenden wurde geraten, solche Aufgaben mehreren Agenten gleichzeitig zu geben und mit verschiedenen Arten von Aufgaben und Prompts zu experimentieren (OpenAI, 2025).
- Interaktive Arbeit im Terminal oder Editor, bei der die Sandbox Routinebefehle ohne Rückfrage bei jedem Schritt laufen lässt (Codex-Dokumentation).
- Lange Aufgaben: Im eigenen Projekt von OpenAI arbeiteten einzelne Codex-Läufe regelmäßig mehr als sechs Stunden an einer Aufgabe (Lopopolo, 2026).
- Binärdateien analysieren: Schmidt et al. (2026) ließen GPT 5.5 über Codex, per MCP mit den Decompilern Ghidra und Binary Ninja verbunden, Quellcode aus verschleierten Programmen zurückgewinnen ([[reverse-engineering|Reverse Engineering]]).

### Stärken und Grenzen

**Stärken**
- Die Sandbox verringert Freigabemüdigkeit: Innerhalb der freigegebenen Grenzen kann Codex lesen, bearbeiten und Routinebefehle ausführen, ohne jedes Mal zu fragen (Codex-Dokumentation).
- Der Cloud-Agent belegt seine Arbeit mit Terminal-Logs und Testergebnissen und meldet Unsicherheit oder fehlschlagende Tests, sodass seine Arbeit überprüfbar ist (OpenAI, 2025).
- Die CLI ist quelloffen, und der Modellendpunkt ist konfigurierbar, auch für ein lokales offenes Modell (Codex-Repository; Bolin, 2026).
- Projektwissen lässt sich in AGENTS.md-Dateien und Skills festhalten; Claude Code und Codex nutzen dasselbe SKILL.md-Format ([[agent-skills|Agent Skills]]).

**Grenzen**
- Laut OpenAI müssen alle vom Agenten erzeugten Codeänderungen vor dem Übernehmen und Ausführen von Menschen geprüft werden (OpenAI, 2025).
- MCP-Werkzeuge liegen außerhalb der Sandbox von Codex und müssen eigene Schutzmechanismen mitbringen (Bolin, 2026).
- Die Effizienz hängt vom Prompt Caching ab; Änderungen an Werkzeugen, Modell oder Sandbox-Einstellungen mitten im Gespräch führen zu Cache-Fehlschlägen (Bolin, 2026).
- Codex übernimmt Muster, die es im Repository vorfindet, auch schlechte, sodass die Codebasis ohne regelmäßiges Aufräumen auseinanderdriftet (Lopopolo, 2026).
- OpenAIs Ergebnisse mit vollständig vom Agenten geschriebenem Code hängen von Struktur und Werkzeugen dieses Repositorys ab und lassen sich ohne ähnlichen Aufwand nicht einfach übertragen (Lopopolo, 2026).

### Vergleich

| | Codex-Modell (2021) | Codex-Cloud-Agent (2025) | Codex CLI und Harness (2026) |
|---|---|---|---|
| Was es ist | GPT-Modell, feinabgestimmt auf öffentlichem GitHub-Code (Chen et al., 2021) | Agent auf codex-1, einer für Softwareentwicklung optimierten Version von o3 (OpenAI, 2025) | Quelloffener lokaler Agent; sein Harness liegt allen Codex-Produkten zugrunde (Bolin, 2026) |
| Wo es läuft | Eine eigene Produktionsversion trieb GitHub Copilot an (Chen et al., 2021) | Isolierter Cloud-Container je Aufgabe (OpenAI, 2025) | Rechner der Entwickler, in einer Sandbox des Betriebssystems (Codex-Dokumentation) |
| Interaktion | Ergänzt Code aus einem Prompt oder Docstring (Chen et al., 2021) | Aufgaben werden asynchron übergeben; Ergebnisse als Commits oder Pull Requests (OpenAI, 2025) | Gespräch im Terminal oder Editor, mit Freigaben (Codex-Dokumentation) |

### In der Praxis
Lopopolo (2026) beschreibt ein Team bei OpenAI, das ein internes Produkt gebaut und ausgeliefert hat, ohne eine Zeile Code von Hand zu schreiben. Ausgehend von einem leeren Repository Ende August 2025 erreichte das Repository in fünf Monaten etwa eine Million Zeilen Code. Rund 1.500 Pull Requests wurden zusammengeführt, gesteuert zunächst von drei und später von sieben Engineers, im Schnitt etwa 3,5 Pull Requests je Person und Tag. Das Team schätzt, dass es etwa ein Zehntel der Zeit brauchte, die das Schreiben von Hand gekostet hätte; das sind eigene Angaben des Teams. Codex schrieb alles, auch Tests, CI-Konfiguration, Dokumentation und die AGENTS.md selbst. Die Aufgabe der Engineers wurde, die Umgebung zu gestalten: Scheiterte Codex, fragten sie, welche Fähigkeit fehlte, und ließen Codex sie bauen (Lopopolo, 2026). Erkenntnisse aus dem Bericht:
- Eine einzige große AGENTS.md scheiterte. Sie verdrängte die eigentliche Aufgabe, ließ alles gleich wichtig erscheinen und veraltete schnell. Eine kurze AGENTS.md mit etwa 100 Zeilen dient nun als Inhaltsverzeichnis, das auf ein strukturiertes docs/-Verzeichnis verweist (Lopopolo, 2026).
- Wissen, das der Agent im Repository nicht erreicht, etwa Chatverläufe oder Dokumente an anderer Stelle, existiert für ihn nicht (Lopopolo, 2026).
- Architekturregeln und „Geschmack“ werden mechanisch durchgesetzt, mit eigenen Lintern und Strukturtests, deren Fehlermeldungen dem Agenten sagen, wie er das Problem behebt (Lopopolo, 2026).
- „AI Slop“ jeden Freitag von Hand aufzuräumen, skalierte nicht. Wiederkehrende Codex-Aufgaben suchen nun nach Abweichungen von einer Reihe „goldener Prinzipien“ und öffnen kleine Refactoring-Pull-Requests (Lopopolo, 2026).

Der Bericht stellt das als gelebte Praxis dar, nicht als belegte Methode; wie sich eine solche Codebasis über Jahre hält, ist offen (Lopopolo, 2026). Die allgemeine Praxis behandeln [[harness-engineering|Harness Engineering]] und [[vibe-coding|Vibe Coding]].

### Merksatz
Codex begann 2021 als GPT-Modell für Code und ist heute der Programmieragent von OpenAI, verfügbar als CLI, Editor-Erweiterung, Desktop-App und Cloud-Dienst. Sein Kern ist eine Agentenschleife mit einer vom Betriebssystem durchgesetzten Sandbox, Freigaberegeln und Anweisungen aus AGENTS.md, und er arbeitet am besten in Repositorys, die ihm klare Struktur, Tests und Dokumentation bieten.

### Quellen

- Bolin, M. (2026). *Unrolling the Codex agent loop.* OpenAI, 23. Januar 2026. [openai.com](https://openai.com/index/unrolling-the-codex-agent-loop/)
- Chen, M. et al. (2021). *Evaluating Large Language Models Trained on Code.* [arXiv:2107.03374](https://arxiv.org/abs/2107.03374)
- Codex-Dokumentation. *Agent approvals & security*; *Sandbox*; *Custom instructions with AGENTS.md.* OpenAI. [Approvals & security](https://learn.chatgpt.com/docs/agent-approvals-security), [Sandbox](https://learn.chatgpt.com/docs/sandboxing), [AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
- Codex-Repository. *openai/codex.* GitHub. [github.com](https://github.com/openai/codex)
- Lopopolo, R. (2026). *Harness engineering: leveraging Codex in an agent-first world.* OpenAI, 11. Februar 2026. [openai.com](https://openai.com/index/harness-engineering/)
- OpenAI (2025). *Introducing Codex.* 16. Mai 2025. [openai.com](https://openai.com/index/introducing-codex/)
- Schmidt, D., Felbauer, P., Gegenhuber, G., König, P., Raubitzek, S., Goldenits, G. & Schrittwieser, S. (2026). *From Binary to Source Code: Measuring LLMs Reverse Engineering Capabilities on Obfuscated Binaries.* [arXiv:2612.05213](https://arxiv.org/abs/2612.05213)
