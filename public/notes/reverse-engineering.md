---
title_en: Reverse Engineering
title_de: Reverse Engineering
entity_type: Concept
sources:
- https://doi.org/10.1109/52.43044
- https://www2.informatik.hu-berlin.de/~wwwcompsoft/projekt98/lehre/taxonomy.htm
- https://arxiv.org/abs/2612.05213
- https://www.gesetze-im-internet.de/geschgehg/__3.html
- https://www.gesetze-im-internet.de/urhg/__69a.html
- https://www.gesetze-im-internet.de/urhg/__69d.html
- https://www.gesetze-im-internet.de/urhg/__69e.html
- https://www.gesetze-im-internet.de/urhg/__69g.html
---

## EN

> **Note:** LLM-generated summary based on the listed sources; it may be incomplete, outdated or wrong. The legal parts are not legal advice; only the official German text is binding.

### TL;DR
Reverse engineering is the analysis of an existing system to identify its components and their interrelationships and to represent it in another form or at a higher level of abstraction (Chikofsky & Cross, 1990). In software it ranges from documenting legacy code to recovering source code from compiled binaries, for maintenance, security analysis or interoperability. [[large-language-models|Large language models]] with access to decompilers now reconstruct functionally equivalent source code from most obfuscated native binaries; only virtualisation and some combinations of obfuscation techniques still hold up noticeably (Schmidt et al., 2026). In Germany, observing, studying and testing products is a permitted way to acquire trade secrets, while decompiling software is allowed only within narrow limits.

### How it works

#### Terms of the taxonomy
Chikofsky and Cross (1990) put the competing terms of the field in order for the IEEE Computer Society's committee on reverse engineering. Their definitions, as quoted by the committee (IEEE-CS TCSE, 2000):
- **Forward engineering**: the traditional process from high-level abstractions and implementation-independent designs to the physical implementation of a system.
- **Reverse engineering**: analysing a subject system to identify its components and their interrelationships, and to create representations of the system in another form or at a higher level of abstraction.
- **Redocumentation**: a form of restructuring whose semantically equivalent result is an alternative view meant for people.
- **Design recovery**: a subset of reverse engineering that adds domain knowledge, external information and deduction or fuzzy reasoning to the observations of the system, to find meaningful higher-level abstractions beyond those obtained directly from the system itself.
- **Restructuring**: a transformation from one representation to another at the same relative level of abstraction that preserves the external behaviour and semantics of the system.
- **Reengineering**: examining a subject system to reconstitute it in a new form, and then implementing that new form.

The terms are defined in the context of software maintenance, i.e. modifying a software product after delivery.

#### From binary to source code
For compiled software, reverse engineering starts from the machine code. Compilation removes identifiers and type information and turns structured control flow into low-level jumps; obfuscation goes further by transforming data and control flow, adding opaque computations and combining several transformations. Disassemblers and decompilers such as Ghidra and Binary Ninja turn the binary back into readable representations, and an analyst, or now a language model, reconstructs the program logic from them (Schmidt et al., 2026).

#### Reverse engineering with LLMs
Schmidt et al. (2026) let [[gpt|GPT]] 5.5, run through [[codex|Codex]], reverse engineer 40 C programs based on textbook algorithms (number conversion, sorting, hashing). Each program contained a hidden backdoor that prints "Backdoor triggered!" on a specific input, which separates complete reconstructions from textbook reimplementations of the algorithm. The programs were obfuscated with 18 configurations of 10 Tigress transformations, compiled with GCC (`-O3`, symbols stripped) and analysed through Ghidra and Binary Ninja, both connected via the [[mcp-and-related-protocols|Model Context Protocol]]. A reconstruction only counted as correct if it compiled and passed nine functional tests and the backdoor test.
- Without obfuscation, 85–87.5% of the reconstructions were correct at medium reasoning effort and 92.5% at extra-high effort; with single obfuscations, 78.4–79.8% and 91.7%.
- Encoding literals cut the rate to 63.7% at medium effort, but extra-high effort brought it back to 91.2%.
- Virtualisation, which replaces the program with a virtual instruction set and an interpreter, protected best: 28.8% and 10.1% for its two variants at medium effort, 78.8% and 83.3% at extra-high effort.
- Two layers of obfuscation lowered the medium-effort rate to 71%. Five pairs with virtualisation brought it to 0%, and the order mattered: indirect flattening followed by literal encoding gave 14%, the reverse order 35%.

### When to use it

- Understanding, documenting and maintaining legacy systems whose design documentation is missing or outdated (Chikofsky & Cross, 1990).
- Preparing reengineering, e.g. migrating a system to a new form or a new [[software-architecture|architecture]].
- Security analysis: examining malware for its behaviour, spread and indicators of compromise, or checking closed-source software for vulnerabilities (Schmidt et al., 2026).
- Achieving interoperability of an independently created program with other programs (§ 69e UrhG).
- Assessing how well obfuscation protects one's own software against analysis (Schmidt et al., 2026).

### Strengths and limitations

**Strengths**
- A common vocabulary separates analysis (reverse engineering, design recovery) from change (restructuring, reengineering) (Chikofsky & Cross, 1990).
- LLMs with decompiler access take on much of the expert work: on single obfuscations, up to 91.7% of reconstructions were functionally correct, and the outputs were less complex than the obfuscated input (Schmidt et al., 2026).

**Limitations**
- A recovered program does not have to resemble the original: compilation removes structure, and similarity to the original source code stayed low even without obfuscation (CodeBLEU about 0.28–0.34) (Schmidt et al., 2026).
- Results vary between runs: over three runs, 69% of the tasks always succeeded, 11.4% always failed and the rest only sometimes. Failed runs on obfuscated binaries used more than twice as many tokens as successful ones (Schmidt et al., 2026).
- Partially correct reconstructions are risky, because a program that behaves correctly on most inputs can still hide a backdoor. Binaries that kept their symbols were reconstructed with fewer tokens but slightly less often fully correctly; the authors suspect that the model recognised the algorithm early and then did not inspect the whole behaviour (Schmidt et al., 2026).
- The study fixes one compiler, one set of flags, the x86_64 architecture and one model (Schmidt et al., 2026).

### Comparison

| Approach | How it differs | Suited for |
|----------|----------------|------------|
| Forward engineering | From abstraction to implementation, the opposite direction (Chikofsky & Cross, 1990) | Building new systems |
| Redocumentation | Alternative human-readable views at the same level of abstraction (Chikofsky & Cross, 1990) | Making existing code understandable |
| Design recovery | Adds domain knowledge and external information to the observations (Chikofsky & Cross, 1990) | Recovering design abstractions of legacy systems |
| Reengineering | Analysis followed by a new implementation (Chikofsky & Cross, 1990) | Migrating or renewing systems |
| LLM-based decompilation | A language model reconstructs source code via decompiler tools (Schmidt et al., 2026) | Analysing stripped and obfuscated binaries |

### In practice

Ghidra and Binary Ninja gave LLMs similar overall results (79.3% vs. 78.4% at medium effort), but Ghidra's MCP server, with 251 functions instead of 56, used on average 251,097 instead of 101,313 tokens per run. The two decompilers complemented each other: at least one of them succeeded for 87% of the binaries, compared with below 80% for each on its own. Running the same task again or with the other decompiler therefore increases coverage (Schmidt et al., 2026). For vendors, the results mean that most obfuscation techniques mainly raise the analysis cost; only virtualisation and well-chosen, correctly ordered combinations noticeably resist LLM-based analysis (Schmidt et al., 2026). Outputs should be checked with tests, including for hidden behaviour ([[software-testing|Software Testing]]).

### Regulatory context

- **Trade secrets:** Under the [[geschgehg|GeschGehG]], a trade secret may be acquired in particular by observing, studying, disassembling or testing a product that has been made publicly available, or that the person lawfully possesses and is under no duty to limit acquiring the trade secret (section 3(1) no. 2). It may also be acquired, used or disclosed where a statute or a legal transaction permits it (section 3(2)).
- **Computer programs (UrhG):** Copyright protects all forms of expression of a computer program, but not the ideas and principles underlying an element of the program, including those underlying its interfaces (section 69a(2)). Anyone entitled to use a copy may observe, study or test how the program works in order to determine those ideas and principles, through the loading, displaying, running, transmitting or storing they are entitled to (section 69d(3)).
- **Decompilation:** Reproducing the code or translating its form needs no consent if it is indispensable to obtain the information needed for the interoperability of an independently created program with other programs. The acts must be done by a licensee or another entitled user, the information must not already be readily available to them, and the acts must be limited to the necessary parts of the program. The information obtained may not be used for other purposes, passed on to third parties unless necessary for interoperability, or used for a program with substantially similar expression (section 69e(1)–(2)).
- **Contracts:** Contractual terms that contradict section 69d(2), (3), (5) or (7) or section 69e are void (section 69g(2)); the protection of trade secrets and contractual agreements remains unaffected otherwise (section 69g(1)).

### Key takeaway

Reverse engineering analyses an existing system to understand it and represent it at a higher level of abstraction; language models have made recovering source code from obfuscated binaries far easier, while German law allows studying products but limits decompiling software to interoperability.

### Sources

- Chikofsky, E. J. & Cross, J. H. (1990). *Reverse Engineering and Design Recovery: A Taxonomy.* IEEE Software 7(1), 13–17. [doi:10.1109/52.43044](https://doi.org/10.1109/52.43044)
- IEEE-CS TCSE Committee on Reverse Engineering (2000). *Reengineering & Reverse Engineering Terminology* (definitions of the taxonomy). [Copy at HU Berlin](https://www2.informatik.hu-berlin.de/~wwwcompsoft/projekt98/lehre/taxonomy.htm)
- Schmidt, D., Felbauer, P., Gegenhuber, G., König, P., Raubitzek, S., Goldenits, G. & Schrittwieser, S. (2026). *From Binary to Source Code: Measuring LLMs Reverse Engineering Capabilities on Obfuscated Binaries.* [arXiv:2612.05213](https://arxiv.org/abs/2612.05213)
- Gesetz zum Schutz von Geschäftsgeheimnissen (GeschGehG), § 3. [gesetze-im-internet.de](https://www.gesetze-im-internet.de/geschgehg/__3.html)
- Urheberrechtsgesetz (UrhG), [§ 69a](https://www.gesetze-im-internet.de/urhg/__69a.html), [§ 69d](https://www.gesetze-im-internet.de/urhg/__69d.html), [§ 69e](https://www.gesetze-im-internet.de/urhg/__69e.html), [§ 69g](https://www.gesetze-im-internet.de/urhg/__69g.html)

## DE

> **Hinweis:** LLM-generierte Zusammenfassung auf Grundlage der angegebenen Quellen; sie kann unvollständig, veraltet oder falsch sein. Die rechtlichen Teile sind keine Rechtsberatung; verbindlich ist allein der amtliche Gesetzestext.

### TL;DR
Reverse Engineering ist die Analyse eines bestehenden Systems, um seine Komponenten und deren Beziehungen zu erkennen und das System in einer anderen Form oder auf einer höheren Abstraktionsebene darzustellen (Chikofsky & Cross, 1990). In der Software reicht es von der Dokumentation von Altsystemen bis zur Rückgewinnung von Quellcode aus kompilierten Binärdateien, zur Wartung, zur Sicherheitsanalyse oder für die Interoperabilität. Große Sprachmodelle mit Zugriff auf Decompiler rekonstruieren heute aus den meisten verschleierten nativen Binärdateien funktional gleichwertigen Quellcode; nur Virtualisierung und manche Kombinationen von Verschleierungstechniken halten noch spürbar stand (Schmidt et al., 2026). In Deutschland ist das Beobachten, Untersuchen und Testen von Produkten ein erlaubter Weg, Geschäftsgeheimnisse zu erlangen, das Dekompilieren von Software dagegen nur in engen Grenzen.

### Funktionsweise

#### Begriffe der Taxonomie
Chikofsky und Cross (1990) ordneten die konkurrierenden Begriffe des Fachs für das Komitee der IEEE Computer Society zu Reverse Engineering. Ihre Definitionen, wie das Komitee sie zitiert (IEEE-CS TCSE, 2000):
- **Forward Engineering**: der herkömmliche Weg von abstrakten, implementierungsunabhängigen Entwürfen zur physischen Implementierung eines Systems.
- **Reverse Engineering**: die Analyse eines Systems, um seine Komponenten und deren Beziehungen zu erkennen und Darstellungen des Systems in einer anderen Form oder auf einer höheren Abstraktionsebene zu erzeugen.
- **Redocumentation**: eine Form der Restrukturierung, deren semantisch gleichwertiges Ergebnis eine alternative Sicht für Menschen ist.
- **Design Recovery**: eine Teilmenge des Reverse Engineering, die den Beobachtungen am System Domänenwissen, externe Informationen und Schlussfolgerungen oder unscharfes Schließen hinzufügt, um aussagekräftige Abstraktionen zu finden, die über das direkt aus dem System Ablesbare hinausgehen.
- **Restructuring**: eine Umformung von einer Darstellung in eine andere auf derselben Abstraktionsebene, die äußeres Verhalten und Semantik des Systems bewahrt.
- **Reengineering**: die Untersuchung eines Systems, um es in neuer Form wiederherzustellen, und die anschließende Implementierung dieser neuen Form.

Die Begriffe sind im Kontext der Softwarewartung definiert, also der Änderung eines Softwareprodukts nach seiner Auslieferung.

#### Von der Binärdatei zum Quellcode
Bei kompilierter Software beginnt Reverse Engineering beim Maschinencode. Die Kompilierung entfernt Bezeichner und Typinformationen und macht aus strukturiertem Kontrollfluss einfache Sprünge; Verschleierung (Obfuscation) geht weiter, indem sie Daten- und Kontrollfluss umformt, undurchsichtige Berechnungen einfügt und mehrere Transformationen kombiniert. Disassembler und Decompiler wie Ghidra und Binary Ninja machen die Binärdatei wieder lesbar, und eine analysierende Person oder inzwischen ein Sprachmodell rekonstruiert daraus die Programmlogik (Schmidt et al., 2026).

#### Reverse Engineering mit LLMs
Schmidt et al. (2026) ließen [[gpt|GPT]] 5.5, ausgeführt über [[codex|Codex]], 40 C-Programme auf Grundlage von Lehrbuchalgorithmen (Zahlenumwandlung, Sortieren, Hashing) zurückentwickeln. Jedes Programm enthielt eine versteckte Hintertür, die bei einer bestimmten Eingabe „Backdoor triggered!“ ausgibt; so lassen sich vollständige Rekonstruktionen von Lehrbuch-Nachbauten des Algorithmus unterscheiden. Die Programme wurden mit 18 Konfigurationen aus 10 Tigress-Transformationen verschleiert, mit GCC (`-O3`, ohne Symbole) kompiliert und über Ghidra und Binary Ninja analysiert, beide per [[mcp-and-related-protocols|Model Context Protocol]] angebunden. Eine Rekonstruktion galt nur als richtig, wenn sie kompilierte und neun Funktionstests sowie den Hintertür-Test bestand.
- Ohne Verschleierung waren 85–87,5 % der Rekonstruktionen bei mittlerem Reasoning-Aufwand richtig und 92,5 % bei sehr hohem; mit einzelnen Verschleierungen 78,4–79,8 % und 91,7 %.
- Das Kodieren von Literalen senkte die Quote bei mittlerem Aufwand auf 63,7 %, sehr hoher Aufwand brachte sie auf 91,2 % zurück.
- Virtualisierung, die das Programm durch einen virtuellen Befehlssatz und einen Interpreter ersetzt, schützte am besten: 28,8 % und 10,1 % für ihre beiden Varianten bei mittlerem Aufwand, 78,8 % und 83,3 % bei sehr hohem.
- Zwei Verschleierungsschichten senkten die Quote bei mittlerem Aufwand auf 71 %. Fünf Paare mit Virtualisierung brachten sie auf 0 %, und die Reihenfolge zählte: indirektes Flattening vor dem Kodieren von Literalen ergab 14 %, die umgekehrte Reihenfolge 35 %.

### Wann einsetzen

- Altsysteme verstehen, dokumentieren und warten, deren Entwurfsdokumentation fehlt oder veraltet ist (Chikofsky & Cross, 1990).
- Reengineering vorbereiten, etwa die Überführung eines Systems in eine neue Form oder eine neue [[software-architecture|Architektur]].
- Sicherheitsanalyse: Schadsoftware auf Verhalten, Verbreitung und Kompromittierungsindikatoren untersuchen oder Closed-Source-Software auf Schwachstellen prüfen (Schmidt et al., 2026).
- Interoperabilität eines unabhängig geschaffenen Programms mit anderen Programmen herstellen (§ 69e UrhG).
- Einschätzen, wie gut Verschleierung die eigene Software vor Analyse schützt (Schmidt et al., 2026).

### Stärken und Grenzen

**Stärken**
- Ein gemeinsames Vokabular trennt Analyse (Reverse Engineering, Design Recovery) von Veränderung (Restructuring, Reengineering) (Chikofsky & Cross, 1990).
- LLMs mit Decompiler-Zugriff übernehmen einen großen Teil der Expertenarbeit: Bei einzelnen Verschleierungen waren bis zu 91,7 % der Rekonstruktionen funktional richtig, und die Ergebnisse waren weniger komplex als die verschleierte Eingabe (Schmidt et al., 2026).

**Grenzen**
- Ein zurückgewonnenes Programm muss dem Original nicht ähneln: Die Kompilierung entfernt Struktur, und die Ähnlichkeit zum ursprünglichen Quellcode blieb auch ohne Verschleierung gering (CodeBLEU etwa 0,28–0,34) (Schmidt et al., 2026).
- Die Ergebnisse schwanken zwischen Läufen: Über drei Läufe gelangen 69 % der Aufgaben immer, 11,4 % nie und der Rest nur manchmal. Gescheiterte Läufe bei verschleierten Binärdateien verbrauchten mehr als doppelt so viele Tokens wie erfolgreiche (Schmidt et al., 2026).
- Teilweise richtige Rekonstruktionen sind riskant, weil ein Programm, das sich bei den meisten Eingaben richtig verhält, trotzdem eine Hintertür verbergen kann. Binärdateien mit erhaltenen Symbolen wurden mit weniger Tokens, aber etwas seltener vollständig richtig rekonstruiert; die Autoren vermuten, dass das Modell den Algorithmus früh erkannte und dann nicht mehr das ganze Verhalten prüfte (Schmidt et al., 2026).
- Die Studie legt einen Compiler, einen Satz Compiler-Flags, die Architektur x86_64 und ein Modell fest (Schmidt et al., 2026).

### Vergleich

| Ansatz | Unterschied | Geeignet für |
|--------|-------------|--------------|
| Forward Engineering | Von der Abstraktion zur Implementierung, die Gegenrichtung (Chikofsky & Cross, 1990) | Neue Systeme bauen |
| Redocumentation | Alternative, für Menschen lesbare Sichten auf derselben Abstraktionsebene (Chikofsky & Cross, 1990) | Bestehenden Code verständlich machen |
| Design Recovery | Ergänzt die Beobachtungen um Domänenwissen und externe Informationen (Chikofsky & Cross, 1990) | Entwurfsabstraktionen von Altsystemen zurückgewinnen |
| Reengineering | Analyse mit anschließender Neuimplementierung (Chikofsky & Cross, 1990) | Systeme migrieren oder erneuern |
| LLM-gestützte Dekompilierung | Ein Sprachmodell rekonstruiert Quellcode über Decompiler-Werkzeuge (Schmidt et al., 2026) | Binärdateien ohne Symbole und mit Verschleierung analysieren |

### In der Praxis

Ghidra und Binary Ninja führten bei LLMs insgesamt zu ähnlichen Ergebnissen (79,3 % gegenüber 78,4 % bei mittlerem Aufwand), doch der MCP-Server von Ghidra mit 251 statt 56 Funktionen verbrauchte im Schnitt 251.097 statt 101.313 Tokens je Lauf. Die beiden Decompiler ergänzten sich: Mindestens einer war bei 87 % der Binärdateien erfolgreich, jeder für sich bei weniger als 80 %. Dieselbe Aufgabe erneut oder mit dem anderen Decompiler auszuführen, erhöht daher die Abdeckung (Schmidt et al., 2026). Für Softwarehersteller heißt das: Die meisten Verschleierungstechniken erhöhen vor allem den Analyseaufwand; nur Virtualisierung und gut gewählte, richtig geordnete Kombinationen widerstehen einer LLM-gestützten Analyse spürbar (Schmidt et al., 2026). Ergebnisse sollten mit Tests geprüft werden, auch auf verborgenes Verhalten ([[software-testing|Softwaretests]]).

### Regulatorischer Kontext

- **Geschäftsgeheimnisse:** Nach dem [[geschgehg|GeschGehG]] darf ein Geschäftsgeheimnis insbesondere erlangt werden durch ein Beobachten, Untersuchen, Rückbauen oder Testen eines Produkts oder Gegenstands, das oder der öffentlich verfügbar gemacht wurde oder sich im rechtmäßigen Besitz der handelnden Person befindet, sofern diese keiner Pflicht zur Beschränkung der Erlangung des Geschäftsgeheimnisses unterliegt (§ 3 Abs. 1 Nr. 2). Erlangen, Nutzen oder Offenlegen ist außerdem erlaubt, wenn dies durch Gesetz, aufgrund eines Gesetzes oder durch Rechtsgeschäft gestattet ist (§ 3 Abs. 2).
- **Computerprogramme (UrhG):** Geschützt sind alle Ausdrucksformen eines Computerprogramms, nicht aber die Ideen und Grundsätze, die einem Element des Programms zugrunde liegen, einschließlich der den Schnittstellen zugrundeliegenden (§ 69a Abs. 2). Wer zur Verwendung eines Vervielfältigungsstücks berechtigt ist, darf ohne Zustimmung das Funktionieren des Programms beobachten, untersuchen oder testen, um diese Ideen und Grundsätze zu ermitteln, wenn dies durch Handlungen zum Laden, Anzeigen, Ablaufen, Übertragen oder Speichern geschieht, zu denen er berechtigt ist (§ 69d Abs. 3).
- **Dekompilierung:** Die Vervielfältigung des Codes oder die Übersetzung der Codeform braucht keine Zustimmung, wenn sie unerlässlich ist, um die Informationen zur Herstellung der Interoperabilität eines unabhängig geschaffenen Programms mit anderen Programmen zu erhalten. Die Handlungen müssen von Lizenznehmern oder anderen Berechtigten vorgenommen werden, die Informationen dürfen ihnen noch nicht ohne Weiteres zugänglich sein, und die Handlungen müssen sich auf die dafür notwendigen Programmteile beschränken. Die gewonnenen Informationen dürfen nicht zu anderen Zwecken verwendet, nur soweit für die Interoperabilität notwendig an Dritte weitergegeben und nicht für ein Programm mit im Wesentlichen ähnlicher Ausdrucksform verwendet werden (§ 69e Abs. 1–2).
- **Verträge:** Vertragliche Bestimmungen, die im Widerspruch zu § 69d Abs. 2, 3, 5 oder 7 oder zu § 69e stehen, sind nichtig (§ 69g Abs. 2); der Schutz von Geschäfts- und Betriebsgeheimnissen und schuldrechtliche Vereinbarungen bleiben im Übrigen unberührt (§ 69g Abs. 1).

### Merksatz

Reverse Engineering analysiert ein bestehendes System, um es zu verstehen und auf einer höheren Abstraktionsebene darzustellen; Sprachmodelle haben die Rückgewinnung von Quellcode aus verschleierten Binärdateien stark erleichtert, während das deutsche Recht das Untersuchen von Produkten erlaubt, das Dekompilieren von Software aber auf die Interoperabilität beschränkt.

### Quellen

- Chikofsky, E. J. & Cross, J. H. (1990). *Reverse Engineering and Design Recovery: A Taxonomy.* IEEE Software 7(1), 13–17. [doi:10.1109/52.43044](https://doi.org/10.1109/52.43044)
- IEEE-CS TCSE Committee on Reverse Engineering (2000). *Reengineering & Reverse Engineering Terminology* (Definitionen der Taxonomie). [Kopie an der HU Berlin](https://www2.informatik.hu-berlin.de/~wwwcompsoft/projekt98/lehre/taxonomy.htm)
- Schmidt, D., Felbauer, P., Gegenhuber, G., König, P., Raubitzek, S., Goldenits, G. & Schrittwieser, S. (2026). *From Binary to Source Code: Measuring LLMs Reverse Engineering Capabilities on Obfuscated Binaries.* [arXiv:2612.05213](https://arxiv.org/abs/2612.05213)
- Gesetz zum Schutz von Geschäftsgeheimnissen (GeschGehG), § 3. [gesetze-im-internet.de](https://www.gesetze-im-internet.de/geschgehg/__3.html)
- Urheberrechtsgesetz (UrhG), [§ 69a](https://www.gesetze-im-internet.de/urhg/__69a.html), [§ 69d](https://www.gesetze-im-internet.de/urhg/__69d.html), [§ 69e](https://www.gesetze-im-internet.de/urhg/__69e.html), [§ 69g](https://www.gesetze-im-internet.de/urhg/__69g.html)
