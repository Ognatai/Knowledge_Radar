---
title_en: AI and the Economy
title_de: KI und Wirtschaft
entity_type: Concept
sources:
- https://arxiv.org/abs/2303.10130
- https://arxiv.org/abs/2304.11771
- https://economics.mit.edu/sites/default/files/2024-04/The%20Simple%20Macroeconomics%20of%20AI.pdf
- https://digitaleconomy.stanford.edu/wp-content/uploads/2025/08/Canaries_BrynjolfssonChandarChen.pdf
---

## EN

> **Note:** LLM-generated summary based on the listed sources; it may be incomplete, outdated or wrong.

### TL;DR
How generative AI changes work, productivity and incomes is measured at three levels: which tasks [[large-language-models|large language models]] could speed up (exposure), how much they speed up work where they are used (field studies), and what this adds up to for the economy as a whole. About 80% of US workers have at least 10% of their tasks exposed to LLMs (Eloundou et al., 2023); in customer support, an AI assistant raised productivity by 15% on average and most for the least experienced (Brynjolfsson et al., 2025). Aggregated with a task-based model, these effects come to at most about 0.7% more total factor productivity over ten years (Acemoglu, 2024). In the labour market there is no sign of economy-wide job losses so far, but employment of 22- to 25-year-olds in exposed occupations has fallen behind that of their peers, mainly through less hiring (Brynjolfsson et al., 2026).

### How it works

#### 1. Exposure of tasks
Eloundou et al. (2023) rated each work task of the O*NET database by whether access to an LLM would cut the time needed for it at equal quality by at least half. A task counts as directly exposed (E1) if a chat interface such as [[chatgpt|ChatGPT]] alone achieves this, as exposed through LLM-powered applications (E2) if additional software built on the model would be needed, and as not exposed (E0) otherwise, for example when it requires much in-person interaction. Human annotators and [[gpt|GPT-4]] applied the rubric. With access to an LLM, about 15% of all tasks in the US could be done significantly faster at the same quality; with software built on LLMs, 47–56%. About 19% of workers may see at least half of their tasks exposed. Occupations with higher wages are more exposed; programming and writing skills go along with higher exposure, science and critical thinking with lower. Exposure is meant as a proxy for potential impact and does not distinguish between supporting and replacing work, nor does it predict when tools will be adopted.

#### 2. Productivity where AI is used
Brynjolfsson, Li and Raymond (2025) studied the staggered introduction of a GPT-based assistant that suggests replies in real time to 5,172 customer support agents of a large software firm; agents remained responsible for the conversation. Resolved issues per hour rose by 15% on average. The least skilled fifth of agents gained 36%, the most skilled saw no productivity gain and small declines in resolution rates and customer satisfaction. Agents with two months of tenure and the assistant performed as well as agents with more than six months without it, and gains partly persisted during outages of the tool. Customers were more polite and asked less often for a manager, and fewer agents left.

#### 3. From tasks to the whole economy
Acemoglu (2024) links the two levels with a task-based model: as long as AI works through cost savings in individual tasks, aggregate productivity gains follow from the share of tasks affected and the average cost savings in these tasks (a version of Hulten's theorem). He takes 19.9% of US tasks as exposed (from Eloundou et al.), assumes that 23% of these can be automated profitably within ten years, i.e. 4.6% of all tasks, and uses average labour cost savings of 27%, about 15.4% of total costs. This gives at most 0.71% more total factor productivity over ten years (about 0.07% per year) and around 1.1% more GDP, or 1.6–1.8% if investment follows the pattern of earlier automation technologies. Because early evidence comes from easy-to-learn tasks, while hard-to-learn tasks lack objective measures of success, he expects even less than 0.55% in productivity gains.

#### 4. Adjustment in the labour market
Brynjolfsson, Chandar and Chen (2026) use high-frequency payroll records of the US payroll provider ADP for millions of workers up to June 2026 and describe six facts:
- No evidence of widespread, economy-wide job displacement.
- Employment of 22- to 25-year-olds in AI-exposed occupations is 19% below where it would be had it kept pace with less-exposed peers; experienced workers show no comparable gap. In levels, it fell by about 11% in the two most exposed fifths of occupations between November 2022 and June 2026, while it grew by about 10% in the three least exposed fifths.
- The gap has widened since it was first documented in August 2025.
- It arises mainly from less hiring of young workers rather than more separations.
- Declines are concentrated in occupations where AI mostly substitutes for human tasks; where it mostly complements workers, employment is flat or rising.
- Adjustment happens through employment, not through base pay.

### When to use it

- Assessing which tasks and occupations an LLM deployment is likely to affect (Eloundou et al., 2023).
- Planning the introduction of AI assistants, onboarding and training, where gains are largest for less experienced staff (Brynjolfsson et al., 2025).
- Checking forecasts of very large growth effects against the share of affected tasks and realistic cost savings (Acemoglu, 2024).
- Following entry-level hiring and career paths in exposed fields such as software development and customer service (Brynjolfsson et al., 2026).

### Strengths and limitations

**Strengths**
- Exposure measures cover the whole economy at the level of individual tasks and can be updated as models improve (Eloundou et al., 2023).
- Field data from real deployments measure actual productivity, quality and staff turnover instead of potential (Brynjolfsson et al., 2025).
- The task-based model makes explicit which assumptions drive aggregate estimates (Acemoglu, 2024).
- Payroll records show changes in almost real time and for subgroups such as young workers (Brynjolfsson et al., 2026).

**Limitations**
- Exposure rests on subjective judgements by annotators and GPT-4, and technical feasibility does not mean that productivity rises or tasks are automated (Eloundou et al., 2023).
- Field studies cover one firm and the medium run and say nothing about aggregate employment or wages; firms could later hire more novices or replace labour altogether (Brynjolfsson et al., 2025).
- Aggregate estimates depend on few task-level studies, mostly of easy-to-learn tasks (Acemoglu, 2024).
- The labour market facts are descriptive, not causal: they weaken when controlling for education, show some diverging trends before generative AI, and are more pronounced in the ADP sample than in national surveys (Brynjolfsson et al., 2026).

### Comparison

| Approach | How it differs | Suited for |
|----------|----------------|------------|
| Task exposure rubric | Rates which tasks LLMs could speed up; potential, not actual effects (Eloundou et al., 2023) | Mapping affected occupations and skills |
| Field study of a deployment | Measures productivity before and after a staggered rollout in one firm (Brynjolfsson et al., 2025) | Effects on workers who use the tool |
| Task-based macro model | Aggregates task share and cost savings to productivity and GDP (Acemoglu, 2024) | Checking growth forecasts |
| Administrative payroll data | Tracks employment by age and exposure over time (Brynjolfsson et al., 2026) | Early signs of labour market shifts |

### In practice

The studies point in the same direction: AI assistance helps most where experience is missing, and the labour market so far adjusts through who gets hired rather than through layoffs or lower pay (Brynjolfsson et al., 2025; Brynjolfsson et al., 2026). This puts entry-level positions in exposed occupations at the centre: they are where assistance raises productivity fastest and where hiring has dropped. Acemoglu (2024) adds that even productivity gains for low-skilled workers can widen inequality if AI creates no new tasks for them, that the gap between capital and labour income is likely to grow, and that some new tasks created by AI, such as designing algorithms for online manipulation, may have negative social value.

### Key takeaway

Generative AI touches a large share of tasks and clearly raises the productivity of less experienced workers, but its measured effect on the whole economy is modest so far, and its first visible labour market effect is fewer entry-level hires in exposed occupations.

### Sources

- Eloundou, T., Manning, S., Mishkin, P. & Rock, D. (2023). *GPTs are GPTs: An Early Look at the Labor Market Impact Potential of Large Language Models.* [arXiv:2303.10130](https://arxiv.org/abs/2303.10130)
- Brynjolfsson, E., Li, D. & Raymond, L. (2025). *Generative AI at Work.* Quarterly Journal of Economics 140(2), 889–942. [arXiv:2304.11771](https://arxiv.org/abs/2304.11771)
- Acemoglu, D. (2024). *The Simple Macroeconomics of AI.* Paper prepared for Economic Policy. [MIT](https://economics.mit.edu/sites/default/files/2024-04/The%20Simple%20Macroeconomics%20of%20AI.pdf)
- Brynjolfsson, E., Chandar, B. & Chen, R. (2026). *Canaries in the Coal Mine? Six Facts about the Recent Employment Effects of Artificial Intelligence.* Stanford Digital Economy Lab, version of August 2026. [PDF](https://digitaleconomy.stanford.edu/wp-content/uploads/2025/08/Canaries_BrynjolfssonChandarChen.pdf)

## DE

> **Hinweis:** LLM-generierte Zusammenfassung auf Grundlage der angegebenen Quellen; sie kann unvollständig, veraltet oder falsch sein.

### TL;DR
Wie generative KI Arbeit, Produktivität und Einkommen verändert, wird auf drei Ebenen gemessen: welche Aufgaben [[large-language-models|große Sprachmodelle]] beschleunigen könnten (Exposure), wie stark sie die Arbeit dort beschleunigen, wo sie eingesetzt werden (Feldstudien), und was das für die Wirtschaft als Ganzes ergibt. Bei etwa 80 % der Beschäftigten in den USA sind mindestens 10 % der Aufgaben gegenüber LLMs exponiert (Eloundou et al., 2023); im Kundensupport steigerte ein KI-Assistent die Produktivität im Schnitt um 15 %, am stärksten bei den Unerfahrensten (Brynjolfsson et al., 2025). Mit einem aufgabenbasierten Modell hochgerechnet ergeben diese Effekte höchstens etwa 0,7 % mehr totale Faktorproduktivität in zehn Jahren (Acemoglu, 2024). Auf dem Arbeitsmarkt gibt es bisher keine Anzeichen für wirtschaftsweite Jobverluste, doch die Beschäftigung von 22- bis 25-Jährigen in exponierten Berufen ist hinter der ihrer Altersgenossen zurückgeblieben, vor allem durch weniger Einstellungen (Brynjolfsson et al., 2026).

### Funktionsweise

#### 1. Exposure von Aufgaben
Eloundou et al. (2023) bewerteten jede Arbeitsaufgabe der O*NET-Datenbank danach, ob Zugang zu einem LLM die benötigte Zeit bei gleicher Qualität mindestens halbieren würde. Eine Aufgabe gilt als direkt exponiert (E1), wenn eine Chat-Oberfläche wie [[chatgpt|ChatGPT]] allein das schafft, als über LLM-gestützte Anwendungen exponiert (E2), wenn zusätzliche Software auf Basis des Modells nötig wäre, und sonst als nicht exponiert (E0), etwa wenn sie viel persönlichen Kontakt erfordert. Menschliche Annotierende und [[gpt|GPT-4]] wendeten das Schema an. Mit Zugang zu einem LLM ließen sich etwa 15 % aller Aufgaben in den USA bei gleicher Qualität deutlich schneller erledigen, mit auf LLMs aufbauender Software 47–56 %. Bei etwa 19 % der Beschäftigten könnte mindestens die Hälfte der Aufgaben exponiert sein. Berufe mit höheren Löhnen sind stärker exponiert; Programmier- und Schreibfähigkeiten gehen mit höherer Exposure einher, naturwissenschaftliche Fähigkeiten und kritisches Denken mit niedrigerer. Exposure ist als Näherung für mögliche Auswirkungen gedacht und unterscheidet weder zwischen unterstützender und ersetzender Wirkung, noch sagt sie voraus, wann Werkzeuge eingeführt werden.

#### 2. Produktivität im Einsatz
Brynjolfsson, Li und Raymond (2025) untersuchten die gestaffelte Einführung eines GPT-basierten Assistenten, der 5.172 Beschäftigten im Kundensupport eines großen Softwareunternehmens in Echtzeit Antworten vorschlägt; die Verantwortung für das Gespräch blieb bei ihnen. Die gelösten Anliegen pro Stunde stiegen im Schnitt um 15 %. Das am wenigsten qualifizierte Fünftel gewann 36 %, die Qualifiziertesten hatten keinen Produktivitätsgewinn und leichte Rückgänge bei Lösungsquote und Kundenzufriedenheit. Beschäftigte mit zwei Monaten Betriebszugehörigkeit und Assistent leisteten so viel wie Beschäftigte mit mehr als sechs Monaten ohne ihn, und die Gewinne blieben bei Ausfällen des Werkzeugs teilweise erhalten. Kundinnen und Kunden waren höflicher und verlangten seltener nach einer vorgesetzten Person, und weniger Beschäftigte kündigten.

#### 3. Von Aufgaben zur Gesamtwirtschaft
Acemoglu (2024) verbindet beide Ebenen mit einem aufgabenbasierten Modell: Solange KI über Kosteneinsparungen bei einzelnen Aufgaben wirkt, ergeben sich die gesamtwirtschaftlichen Produktivitätsgewinne aus dem Anteil betroffener Aufgaben und den durchschnittlichen Einsparungen bei diesen Aufgaben (eine Form des Hulten-Theorems). Er setzt 19,9 % der US-Aufgaben als exponiert an (nach Eloundou et al.), nimmt an, dass 23 % davon innerhalb von zehn Jahren rentabel automatisierbar sind, also 4,6 % aller Aufgaben, und rechnet mit durchschnittlich 27 % eingesparten Arbeitskosten, etwa 15,4 % der Gesamtkosten. Daraus ergeben sich höchstens 0,71 % mehr totale Faktorproduktivität in zehn Jahren (etwa 0,07 % pro Jahr) und rund 1,1 % mehr BIP, oder 1,6–1,8 %, wenn die Investitionen dem Muster früherer Automatisierungstechnologien folgen. Weil frühe Belege von leicht erlernbaren Aufgaben stammen, während schwer erlernbaren Aufgaben objektive Erfolgsmaße fehlen, erwartet er sogar weniger als 0,55 % Produktivitätsgewinn.

#### 4. Anpassung auf dem Arbeitsmarkt
Brynjolfsson, Chandar und Chen (2026) nutzen hochfrequente Lohnabrechnungsdaten des US-Dienstleisters ADP für Millionen Beschäftigte bis Juni 2026 und beschreiben sechs Befunde:
- Keine Belege für einen breiten, wirtschaftsweiten Stellenabbau.
- Die Beschäftigung von 22- bis 25-Jährigen in KI-exponierten Berufen liegt 19 % unter dem Wert, den sie bei gleicher Entwicklung wie bei weniger exponierten Altersgenossen hätte; bei erfahrenen Beschäftigten gibt es keine vergleichbare Lücke. In absoluten Zahlen sank sie zwischen November 2022 und Juni 2026 in den beiden am stärksten exponierten Fünfteln der Berufe um etwa 11 %, während sie in den drei am wenigsten exponierten Fünfteln um etwa 10 % wuchs.
- Die Lücke ist seit ihrer ersten Dokumentation im August 2025 größer geworden.
- Sie entsteht vor allem durch weniger Einstellungen junger Beschäftigter, nicht durch mehr Trennungen.
- Rückgänge konzentrieren sich auf Berufe, in denen KI menschliche Aufgaben überwiegend ersetzt; wo sie die Beschäftigten überwiegend ergänzt, ist die Beschäftigung stabil oder steigt.
- Die Anpassung erfolgt über die Beschäftigung, nicht über das Grundgehalt.

### Wann einsetzen

- Abschätzen, welche Aufgaben und Berufe eine LLM-Einführung voraussichtlich betrifft (Eloundou et al., 2023).
- Die Einführung von KI-Assistenten, Einarbeitung und Schulung planen; die Gewinne sind bei weniger erfahrenen Beschäftigten am größten (Brynjolfsson et al., 2025).
- Prognosen sehr großer Wachstumseffekte am Anteil betroffener Aufgaben und an realistischen Kosteneinsparungen prüfen (Acemoglu, 2024).
- Einstiegseinstellungen und Karrierewege in exponierten Feldern wie Softwareentwicklung und Kundenservice beobachten (Brynjolfsson et al., 2026).

### Stärken und Grenzen

**Stärken**
- Exposure-Maße decken die ganze Wirtschaft auf der Ebene einzelner Aufgaben ab und lassen sich aktualisieren, wenn Modelle besser werden (Eloundou et al., 2023).
- Felddaten aus echten Einführungen messen tatsächliche Produktivität, Qualität und Fluktuation statt Potenzial (Brynjolfsson et al., 2025).
- Das aufgabenbasierte Modell legt offen, welche Annahmen gesamtwirtschaftliche Schätzungen bestimmen (Acemoglu, 2024).
- Lohnabrechnungsdaten zeigen Veränderungen nahezu in Echtzeit und für Teilgruppen wie junge Beschäftigte (Brynjolfsson et al., 2026).

**Grenzen**
- Exposure beruht auf subjektiven Einschätzungen von Annotierenden und GPT-4, und technische Machbarkeit heißt nicht, dass die Produktivität steigt oder Aufgaben automatisiert werden (Eloundou et al., 2023).
- Feldstudien betreffen ein Unternehmen und die mittlere Frist und sagen nichts über gesamtwirtschaftliche Beschäftigung oder Löhne; Unternehmen könnten später mehr Neulinge einstellen oder Arbeit ganz ersetzen (Brynjolfsson et al., 2025).
- Gesamtwirtschaftliche Schätzungen hängen an wenigen Studien auf Aufgabenebene, meist zu leicht erlernbaren Aufgaben (Acemoglu, 2024).
- Die Arbeitsmarktbefunde sind deskriptiv, nicht kausal: Sie schwächen sich ab, wenn für Bildung kontrolliert wird, zeigen teils schon vor generativer KI auseinanderlaufende Trends und sind in der ADP-Stichprobe ausgeprägter als in nationalen Erhebungen (Brynjolfsson et al., 2026).

### Vergleich

| Ansatz | Unterschied | Geeignet für |
|--------|-------------|--------------|
| Exposure-Schema für Aufgaben | Bewertet, welche Aufgaben LLMs beschleunigen könnten; Potenzial, keine tatsächlichen Effekte (Eloundou et al., 2023) | Betroffene Berufe und Fähigkeiten kartieren |
| Feldstudie einer Einführung | Misst die Produktivität vor und nach einer gestaffelten Einführung in einem Unternehmen (Brynjolfsson et al., 2025) | Effekte bei Beschäftigten, die das Werkzeug nutzen |
| Aufgabenbasiertes Makromodell | Rechnet Aufgabenanteil und Kosteneinsparungen zu Produktivität und BIP hoch (Acemoglu, 2024) | Wachstumsprognosen prüfen |
| Administrative Lohnabrechnungsdaten | Verfolgt die Beschäftigung nach Alter und Exposure über die Zeit (Brynjolfsson et al., 2026) | Frühe Anzeichen von Arbeitsmarktverschiebungen |

### In der Praxis

Die Studien weisen in dieselbe Richtung: KI-Unterstützung hilft am meisten, wo Erfahrung fehlt, und der Arbeitsmarkt passt sich bisher darüber an, wer eingestellt wird, nicht über Entlassungen oder niedrigere Löhne (Brynjolfsson et al., 2025; Brynjolfsson et al., 2026). Damit rücken Einstiegsstellen in exponierten Berufen in den Mittelpunkt: Dort steigert Unterstützung die Produktivität am schnellsten, und dort sind die Einstellungen zurückgegangen. Acemoglu (2024) ergänzt, dass selbst Produktivitätsgewinne für gering qualifizierte Beschäftigte die Ungleichheit vergrößern können, wenn KI für sie keine neuen Aufgaben schafft, dass die Lücke zwischen Kapital- und Arbeitseinkommen voraussichtlich wächst und dass manche durch KI entstehende neue Aufgaben, etwa die Entwicklung von Algorithmen zur Online-Manipulation, gesellschaftlich schädlich sein können.

### Merksatz

Generative KI berührt einen großen Teil der Aufgaben und steigert die Produktivität weniger erfahrener Beschäftigter deutlich, doch ihr gemessener Effekt auf die Gesamtwirtschaft ist bisher gering, und ihre erste sichtbare Wirkung auf dem Arbeitsmarkt sind weniger Einstiegseinstellungen in exponierten Berufen.

### Quellen

- Eloundou, T., Manning, S., Mishkin, P. & Rock, D. (2023). *GPTs are GPTs: An Early Look at the Labor Market Impact Potential of Large Language Models.* [arXiv:2303.10130](https://arxiv.org/abs/2303.10130)
- Brynjolfsson, E., Li, D. & Raymond, L. (2025). *Generative AI at Work.* Quarterly Journal of Economics 140(2), 889–942. [arXiv:2304.11771](https://arxiv.org/abs/2304.11771)
- Acemoglu, D. (2024). *The Simple Macroeconomics of AI.* Beitrag für Economic Policy. [MIT](https://economics.mit.edu/sites/default/files/2024-04/The%20Simple%20Macroeconomics%20of%20AI.pdf)
- Brynjolfsson, E., Chandar, B. & Chen, R. (2026). *Canaries in the Coal Mine? Six Facts about the Recent Employment Effects of Artificial Intelligence.* Stanford Digital Economy Lab, Fassung vom August 2026. [PDF](https://digitaleconomy.stanford.edu/wp-content/uploads/2025/08/Canaries_BrynjolfssonChandarChen.pdf)
