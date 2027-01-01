---
title_en: Causal Discovery
title_de: Causal Discovery
entity_type: Method
aliases:
- Causal structure learning
- Causal structure search
- Kausale Strukturlernung
sources:
- https://doi.org/10.3389/fgene.2019.00524
- https://jmlr.org/papers/v8/kalisch07a.html
- https://www.jmlr.org/papers/v3/chickering02b.html
- https://www.jmlr.org/papers/v7/shimizu06a.html
- https://papers.nips.cc/paper_files/paper/2008/hash/f7664060cc52bc6f3d620bcedc94a4b6-Abstract.html
- https://arxiv.org/abs/1803.01422
- https://arxiv.org/abs/2102.13647
- http://jmlr.org/papers/v27/25-1285.html
---

## EN

> **Note:** LLM-generated summary based on the listed sources; it may be incomplete, outdated or wrong.

### TL;DR

Causal discovery infers from data which variables influence which others, usually as a directed graph, when experiments are too expensive, too slow or impossible (Glymour et al., 2019). Constraint-based methods test conditional independencies, score-based methods search for the best-scoring graph, and methods based on functional causal models use asymmetries in the noise to find the direction of an effect (Glymour et al., 2019). Every result depends on assumptions, such as the absence of hidden common causes, and is therefore a hypothesis about the causal structure rather than proof of it. Estimating the size of an effect once the structure is known is the task of [[causal-inference|causal inference]].

### How it works

The input is a table of observations, the output a graph whose arrows stand for direct causes. In between, each family of methods exploits a different trace that a causal structure leaves in the data.

```text
observational data + assumptions
   ├─ constraint-based:   independence tests ──► remove and orient edges ─┐
   ├─ score-based:        score candidate graphs ──► greedy search ───────┼─► equivalence class
   ├─ functional models:  fit both directions ──► independent noise? ─────┼─► directed graph
   └─ continuous:         minimise loss under an acyclicity constraint ───┘
```

#### 1. Graphs and the assumptions behind them

An arrow from X to Y in a causal graph is a claim about an experiment: if all other variables were held fixed and X were changed, Y would change too. Two assumptions connect such a graph to data (Glymour et al., 2019):

- **Causal Markov assumption:** given its direct causes, every variable is independent of all variables that are not its direct or indirect effects.
- **Faithfulness:** the data contain no additional independencies that do not follow from the graph.

Different graphs can imply exactly the same independencies. They form a Markov equivalence class, and independence tests alone cannot tell its members apart (Glymour et al., 2019).

#### 2. Constraint-based methods: PC and FCI

The PC algorithm starts with a graph in which every variable is connected to every other one. It removes the edge between two variables as soon as they turn out to be independent, first without conditions, then given one other variable, then given two, and so on. It then orients edges: if A and C are both connected to B but not to each other, and B was not needed to make them independent, both arrows must point to B (Glymour et al., 2019).

The result is a graph with directed and undirected edges (CPDAG) that represents the whole equivalence class; an undirected edge means that the direction remains open. PC assumes that there are no hidden common causes. The FCI algorithm drops this assumption and can mark pairs of variables that must share an unobserved cause (Glymour et al., 2019). Kalisch & Bühlmann (2007) proved that PC is consistent for very high-dimensional, sparse graphs with Gaussian data, even if the number of variables grows quickly with the sample size.

#### 3. Score-based methods: GES

Greedy Equivalence Search (GES) works the other way round: it starts with an empty graph, adds the edge that improves a score such as the Bayesian Information Criterion the most, and then removes edges as long as that improves the score further (Glymour et al., 2019). It searches over equivalence classes rather than individual graphs. Chickering (2002) proved that this two-phase greedy search finds the right structure in the limit of large samples, if the distribution can be represented perfectly by a directed acyclic graph. With finite data, PC and GES can give different results (Glymour et al., 2019).

#### 4. Functional causal models: LiNGAM and additive noise

These methods describe an effect as a function of its causes plus noise, `Y = f(X) + E`, where the noise `E` is independent of the cause. If the form of `f` and the noise is suitably restricted, this independence holds only in the true direction. To decide between X → Y and Y → X, one fits both models and checks in which one the residual is independent of the presumed cause (Glymour et al., 2019).

- **LiNGAM** assumes linear relations, non-Gaussian noise and no hidden common causes. Under these conditions, it identifies the complete structure with independent component analysis (Shimizu et al., 2006).
- **Additive noise models** allow nonlinear relations; Hoyer et al. (2008) showed that nonlinearity actually helps, because it typically reveals the direction.

Linear relations with Gaussian noise are the unfavourable special case: there, both directions fit equally well (Glymour et al., 2019).

#### 5. Continuous optimisation: NOTEARS

The number of possible acyclic graphs grows superexponentially with the number of variables. NOTEARS avoids searching through them: it expresses "the graph has no cycles" as a smooth equation on the matrix of edge weights, so that standard numerical solvers can learn the structure (Zheng et al., 2018).

#### Origin and variants

PC and FCI go back to Spirtes, Glymour and Scheines; GES, LiNGAM and additive noise models followed in the 2000s (Glymour et al., 2019). Newer methods combine the families. Huang & Zhou (2026), for example, start from an equivalence class and orient its undirected edges one after the other with an additive noise model, in an order determined by how well each edge fits the model.

### When to use it

- When experiments are too expensive, too slow or impossible and a first map of plausible causal relations is needed (Glymour et al., 2019).
- When candidates for later experiments have to be narrowed down.
- Not when the structure is already known and only the size of an effect is of interest: that is a question for [[causal-inference|causal inference]].
- Not when prediction is enough: a predictive model does not need causal directions.

### Strengths and limitations

**Strengths**
- Works with purely observational data (Glymour et al., 2019).
- PC and GES scale to tens of thousands of variables if the relations are linear and the graph is sparse (Glymour et al., 2019).
- Functional causal models can find a direction even for only two variables, where independence tests cannot help (Glymour et al., 2019).

**Limitations**
- Hidden common causes mislead most methods; FCI is an exception (Glymour et al., 2019).
- Constraint-based methods may need very large samples for reliable tests, and often leave directions open (Glymour et al., 2019).
- Measurement error, selection bias and values that are not missing completely at random can distort the result (Glymour et al., 2019).
- Good results on simulated data may not carry over to real data (Reisach et al., 2021).

### Comparison

| Approach | How it differs | Suited for |
|----------|----------------|------------|
| PC | Independence tests, no hidden common causes (Glymour et al., 2019) | Many variables, sparse graphs |
| FCI | Like PC, but allows hidden common causes (Glymour et al., 2019) | Data with possible unobserved confounding |
| GES | Greedy search with a score (Chickering, 2002) | Same setting as PC, without individual tests |
| LiNGAM | Linear, non-Gaussian noise; unique directions (Shimizu et al., 2006) | Continuous data with linear relations |
| Additive noise models | Nonlinear functions with additive noise (Hoyer et al., 2008) | Direction between continuous variables |
| NOTEARS | Continuous optimisation instead of combinatorial search (Zheng et al., 2018) | Learning with standard solvers, on carefully scaled data |
| [[causal-inference\|Causal inference]] | Assumes a structure and estimates effects | Size of a known effect |

### In practice

Reisach et al. (2021) showed how misleading benchmarks can be: in commonly simulated data, the variance of the variables tends to increase along the causal order. Some continuous methods owe their remarkable results largely to this pattern, and a simple baseline that exploits it does equally well. Once the data were standardised, the same methods no longer found the true graph. Results should therefore be checked for whether they change with the units of measurement.

For [[time-series-analysis|time series]], the sampling rate matters: Granger causality is accurate if the data are recorded as fast as the effects propagate, but very sensitive to data that are sampled too rarely or aggregated (Glymour et al., 2019).

### Key takeaway

Causal discovery derives candidate causal graphs from observational data; how far they can be trusted depends on whether the assumptions of the chosen method hold.

### Sources

- Glymour, C., Zhang, K. & Spirtes, P. (2019). *Review of Causal Discovery Methods Based on Graphical Models.* Frontiers in Genetics 10. [doi:10.3389/fgene.2019.00524](https://doi.org/10.3389/fgene.2019.00524)
- Kalisch, M. & Bühlmann, P. (2007). *Estimating High-Dimensional Directed Acyclic Graphs with the PC-Algorithm.* JMLR 8. [jmlr.org](https://jmlr.org/papers/v8/kalisch07a.html) (abstract)
- Chickering, D. M. (2002). *Optimal Structure Identification With Greedy Search.* JMLR 3. [jmlr.org](https://www.jmlr.org/papers/v3/chickering02b.html) (abstract)
- Shimizu, S. et al. (2006). *A Linear Non-Gaussian Acyclic Model for Causal Discovery.* JMLR 7. [jmlr.org](https://www.jmlr.org/papers/v7/shimizu06a.html) (abstract)
- Hoyer, P. O. et al. (2008). *Nonlinear causal discovery with additive noise models.* NeurIPS 2008. [papers.nips.cc](https://papers.nips.cc/paper_files/paper/2008/hash/f7664060cc52bc6f3d620bcedc94a4b6-Abstract.html) (abstract)
- Zheng, X. et al. (2018). *DAGs with NO TEARS: Continuous Optimization for Structure Learning.* NeurIPS 2018. [arXiv:1803.01422](https://arxiv.org/abs/1803.01422) (abstract)
- Reisach, A. G., Seiler, C. & Weichwald, S. (2021). *Beware of the Simulated DAG! Causal Discovery Benchmarks May Be Easy To Game.* NeurIPS 2021. [arXiv:2102.13647](https://arxiv.org/abs/2102.13647) (abstract)
- Huang, S. & Zhou, Q. (2026). *Nonlinear Causal Discovery through a Sequential Edge Orientation Approach.* JMLR 27. [jmlr.org](http://jmlr.org/papers/v27/25-1285.html) (abstract)

## DE

> **Hinweis:** LLM-generierte Zusammenfassung auf Grundlage der angegebenen Quellen; sie kann unvollständig, veraltet oder falsch sein.

### TL;DR

Causal Discovery leitet aus Daten ab, welche Variablen welche anderen beeinflussen, meist in Form eines gerichteten Graphen, wenn Experimente zu teuer, zu langwierig oder unmöglich sind (Glymour et al., 2019). Constraint-basierte Verfahren testen bedingte Unabhängigkeiten, score-basierte Verfahren suchen den Graphen mit der besten Bewertung, und Verfahren auf Basis funktionaler Kausalmodelle nutzen Asymmetrien im Rauschen, um die Richtung eines Effekts zu finden (Glymour et al., 2019). Jedes Ergebnis hängt von Annahmen ab, etwa dass es keine verborgenen gemeinsamen Ursachen gibt, und ist daher eine Hypothese über die kausale Struktur, kein Beweis. Wie groß ein Effekt bei bekannter Struktur ist, schätzt die [[causal-inference|kausale Inferenz]].

### Funktionsweise

Eingabe ist eine Tabelle mit Beobachtungen, Ausgabe ein Graph, dessen Pfeile für direkte Ursachen stehen. Dazwischen nutzt jede Verfahrensfamilie eine andere Spur, die eine kausale Struktur in den Daten hinterlässt.

```text
Beobachtungsdaten + Annahmen
   ├─ constraint-basiert:   Unabhängigkeitstests ──► Kanten entfernen, ausrichten ─┐
   ├─ score-basiert:        Graphen bewerten ──► gierige Suche ────────────────────┼─► Äquivalenzklasse
   ├─ funktionale Modelle:  beide Richtungen anpassen ──► Rauschen unabhängig? ────┼─► gerichteter Graph
   └─ kontinuierlich:       Verlust minimieren, Zyklenfreiheit als Nebenbedingung ─┘
```

#### 1. Graphen und die Annahmen dahinter

Ein Pfeil von X nach Y in einem kausalen Graphen ist eine Aussage über ein Experiment: Würden alle anderen Variablen festgehalten und X verändert, änderte sich auch Y. Zwei Annahmen verbinden einen solchen Graphen mit Daten (Glymour et al., 2019):

- **Kausale Markov-Annahme:** Sind ihre direkten Ursachen gegeben, ist jede Variable unabhängig von allen Variablen, die nicht zu ihren direkten oder indirekten Wirkungen gehören.
- **Faithfulness (Treue):** Die Daten enthalten keine zusätzlichen Unabhängigkeiten, die nicht aus dem Graphen folgen.

Verschiedene Graphen können genau dieselben Unabhängigkeiten nach sich ziehen. Sie bilden eine Markov-Äquivalenzklasse, deren Mitglieder sich durch Unabhängigkeitstests allein nicht unterscheiden lassen (Glymour et al., 2019).

#### 2. Constraint-basierte Verfahren: PC und FCI

Der PC-Algorithmus beginnt mit einem Graphen, in dem jede Variable mit jeder anderen verbunden ist. Er entfernt die Kante zwischen zwei Variablen, sobald sie sich als unabhängig erweisen, zunächst ohne Bedingung, dann gegeben eine weitere Variable, dann gegeben zwei und so weiter. Danach richtet er Kanten aus: Sind A und C beide mit B verbunden, aber nicht miteinander, und wurde B nicht gebraucht, um sie unabhängig zu machen, müssen beide Pfeile auf B zeigen (Glymour et al., 2019).

Das Ergebnis ist ein Graph mit gerichteten und ungerichteten Kanten (CPDAG), der die gesamte Äquivalenzklasse darstellt; eine ungerichtete Kante bedeutet, dass die Richtung offen bleibt. PC setzt voraus, dass es keine verborgenen gemeinsamen Ursachen gibt. Der FCI-Algorithmus verzichtet auf diese Annahme und kann Variablenpaare kennzeichnen, die eine unbeobachtete Ursache teilen müssen (Glymour et al., 2019). Kalisch & Bühlmann (2007) bewiesen, dass PC für sehr hochdimensionale, dünn besetzte Graphen mit gaußverteilten Daten konsistent ist, selbst wenn die Zahl der Variablen schnell mit dem Stichprobenumfang wächst.

#### 3. Score-basierte Verfahren: GES

Greedy Equivalence Search (GES) geht umgekehrt vor: Das Verfahren beginnt mit einem leeren Graphen, fügt jeweils die Kante hinzu, die eine Bewertung wie das Bayessche Informationskriterium am stärksten verbessert, und entfernt anschließend Kanten, solange das die Bewertung weiter verbessert (Glymour et al., 2019). Gesucht wird über Äquivalenzklassen statt über einzelne Graphen. Chickering (2002) bewies, dass diese zweiphasige gierige Suche im Grenzfall großer Stichproben die richtige Struktur findet, sofern sich die Verteilung durch einen gerichteten azyklischen Graphen perfekt darstellen lässt. Bei endlichen Daten können PC und GES verschiedene Ergebnisse liefern (Glymour et al., 2019).

#### 4. Funktionale Kausalmodelle: LiNGAM und additives Rauschen

Diese Verfahren beschreiben eine Wirkung als Funktion ihrer Ursachen plus Rauschen, `Y = f(X) + E`, wobei das Rauschen `E` von der Ursache unabhängig ist. Sind die Form von `f` und das Rauschen geeignet eingeschränkt, gilt diese Unabhängigkeit nur in der wahren Richtung. Um zwischen X → Y und Y → X zu entscheiden, werden beide Modelle angepasst und geprüft, in welchem das Residuum von der vermuteten Ursache unabhängig ist (Glymour et al., 2019).

- **LiNGAM** setzt lineare Zusammenhänge, nicht-gaußsches Rauschen und das Fehlen verborgener gemeinsamer Ursachen voraus. Unter diesen Bedingungen bestimmt es die vollständige Struktur mit Independent Component Analysis (Shimizu et al., 2006).
- **Modelle mit additivem Rauschen** lassen nichtlineare Zusammenhänge zu; Hoyer et al. (2008) zeigten, dass Nichtlinearität sogar hilft, weil sie die Richtung in der Regel erkennen lässt.

Lineare Zusammenhänge mit gaußschem Rauschen sind der ungünstige Sonderfall: Dort passen beide Richtungen gleich gut (Glymour et al., 2019).

#### 5. Kontinuierliche Optimierung: NOTEARS

Die Zahl möglicher azyklischer Graphen wächst superexponentiell mit der Zahl der Variablen. NOTEARS vermeidet es, sie zu durchsuchen: Die Bedingung „der Graph hat keine Zyklen“ wird als glatte Gleichung über der Matrix der Kantengewichte ausgedrückt, sodass numerische Standardverfahren die Struktur lernen können (Zheng et al., 2018).

#### Ursprung und Varianten

PC und FCI gehen auf Spirtes, Glymour und Scheines zurück; GES, LiNGAM und Modelle mit additivem Rauschen folgten in den 2000er-Jahren (Glymour et al., 2019). Neuere Verfahren verbinden die Familien. Huang & Zhou (2026) etwa gehen von einer Äquivalenzklasse aus und richten deren ungerichtete Kanten nacheinander mit einem Modell mit additivem Rauschen aus, in einer Reihenfolge, die davon abhängt, wie gut die jeweilige Kante zum Modell passt.

### Wann einsetzen

- Wenn Experimente zu teuer, zu langwierig oder unmöglich sind und eine erste Karte plausibler kausaler Beziehungen gebraucht wird (Glymour et al., 2019).
- Wenn Kandidaten für spätere Experimente eingegrenzt werden sollen.
- Nicht, wenn die Struktur bereits bekannt ist und nur die Größe eines Effekts interessiert: Das ist eine Frage der [[causal-inference|kausalen Inferenz]].
- Nicht, wenn eine Vorhersage genügt: Ein Vorhersagemodell braucht keine kausalen Richtungen.

### Stärken und Grenzen

**Stärken**
- Funktioniert mit reinen Beobachtungsdaten (Glymour et al., 2019).
- PC und GES skalieren auf Zehntausende Variablen, wenn die Zusammenhänge linear sind und der Graph dünn besetzt ist (Glymour et al., 2019).
- Funktionale Kausalmodelle können schon bei nur zwei Variablen eine Richtung finden, wo Unabhängigkeitstests nicht weiterhelfen (Glymour et al., 2019).

**Einschränkungen**
- Verborgene gemeinsame Ursachen führen die meisten Verfahren in die Irre; FCI ist eine Ausnahme (Glymour et al., 2019).
- Constraint-basierte Verfahren brauchen für verlässliche Tests unter Umständen sehr große Stichproben und lassen Richtungen oft offen (Glymour et al., 2019).
- Messfehler, Selektionsverzerrung und nicht völlig zufällig fehlende Werte können das Ergebnis verfälschen (Glymour et al., 2019).
- Gute Ergebnisse auf simulierten Daten übertragen sich möglicherweise nicht auf reale Daten (Reisach et al., 2021).

### Vergleich

| Ansatz | Unterschiede | Geeignet für |
|----------|----------------|------------|
| PC | Unabhängigkeitstests, keine verborgenen gemeinsamen Ursachen (Glymour et al., 2019) | Viele Variablen, dünn besetzte Graphen |
| FCI | Wie PC, erlaubt aber verborgene gemeinsame Ursachen (Glymour et al., 2019) | Daten mit möglichem unbeobachtetem Confounding |
| GES | Gierige Suche mit einer Bewertung (Chickering, 2002) | Gleicher Einsatz wie PC, ohne einzelne Tests |
| LiNGAM | Linear, nicht-gaußsches Rauschen; eindeutige Richtungen (Shimizu et al., 2006) | Stetige Daten mit linearen Zusammenhängen |
| Modelle mit additivem Rauschen | Nichtlineare Funktionen mit additivem Rauschen (Hoyer et al., 2008) | Richtung zwischen stetigen Variablen |
| NOTEARS | Kontinuierliche Optimierung statt kombinatorischer Suche (Zheng et al., 2018) | Lernen mit Standardverfahren, bei sorgfältig skalierten Daten |
| [[causal-inference\|Kausale Inferenz]] | Setzt eine Struktur voraus und schätzt Effekte | Größe eines bekannten Effekts |

### In der Praxis

Wie irreführend Benchmarks sein können, zeigten Reisach et al. (2021): In üblichen simulierten Daten nimmt die Varianz der Variablen tendenziell entlang der kausalen Reihenfolge zu. Einige kontinuierliche Verfahren verdanken ihre bemerkenswerten Ergebnisse weitgehend diesem Muster, und eine einfache Baseline, die es ausnutzt, schneidet ebenso gut ab. Nach einer Standardisierung der Daten fanden dieselben Verfahren den wahren Graphen nicht mehr. Ergebnisse sollten daher darauf geprüft werden, ob sie sich mit den Maßeinheiten ändern.

Bei [[time-series-analysis|Zeitreihen]] kommt es auf die Abtastrate an: Granger-Kausalität ist genau, wenn die Daten so schnell erfasst werden, wie sich die Effekte ausbreiten, reagiert aber sehr empfindlich auf zu selten erhobene oder aggregierte Daten (Glymour et al., 2019).

### Merksatz

Causal Discovery leitet aus Beobachtungsdaten mögliche kausale Graphen ab; wie weit ihnen zu trauen ist, hängt davon ab, ob die Annahmen des gewählten Verfahrens zutreffen.

### Quellen

- Glymour, C., Zhang, K. & Spirtes, P. (2019). *Review of Causal Discovery Methods Based on Graphical Models.* Frontiers in Genetics 10. [doi:10.3389/fgene.2019.00524](https://doi.org/10.3389/fgene.2019.00524)
- Kalisch, M. & Bühlmann, P. (2007). *Estimating High-Dimensional Directed Acyclic Graphs with the PC-Algorithm.* JMLR 8. [jmlr.org](https://jmlr.org/papers/v8/kalisch07a.html) (Abstract)
- Chickering, D. M. (2002). *Optimal Structure Identification With Greedy Search.* JMLR 3. [jmlr.org](https://www.jmlr.org/papers/v3/chickering02b.html) (Abstract)
- Shimizu, S. et al. (2006). *A Linear Non-Gaussian Acyclic Model for Causal Discovery.* JMLR 7. [jmlr.org](https://www.jmlr.org/papers/v7/shimizu06a.html) (Abstract)
- Hoyer, P. O. et al. (2008). *Nonlinear causal discovery with additive noise models.* NeurIPS 2008. [papers.nips.cc](https://papers.nips.cc/paper_files/paper/2008/hash/f7664060cc52bc6f3d620bcedc94a4b6-Abstract.html) (Abstract)
- Zheng, X. et al. (2018). *DAGs with NO TEARS: Continuous Optimization for Structure Learning.* NeurIPS 2018. [arXiv:1803.01422](https://arxiv.org/abs/1803.01422) (Abstract)
- Reisach, A. G., Seiler, C. & Weichwald, S. (2021). *Beware of the Simulated DAG! Causal Discovery Benchmarks May Be Easy To Game.* NeurIPS 2021. [arXiv:2102.13647](https://arxiv.org/abs/2102.13647) (Abstract)
- Huang, S. & Zhou, Q. (2026). *Nonlinear Causal Discovery through a Sequential Edge Orientation Approach.* JMLR 27. [jmlr.org](http://jmlr.org/papers/v27/25-1285.html) (Abstract)
