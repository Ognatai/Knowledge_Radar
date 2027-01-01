---
title_en: End-to-End Encryption
title_de: Ende-zu-Ende-Verschlüsselung
entity_type: Concept
aliases:
- E2EE
- End-to-end encrypted
- Ende-zu-Ende-verschlüsselt
sources:
- https://signal.org/docs/specifications/x3dh/
- https://signal.org/docs/specifications/pqxdh/
- https://signal.org/docs/specifications/doubleratchet/
- https://www.rfc-editor.org/rfc/rfc9420
- https://www.rfc-editor.org/rfc/rfc9750
- https://arxiv.org/abs/2411.11194
- https://arxiv.org/abs/2511.20252
- https://media.ccc.de/v/40c3-2718-end-to-end-encryption-is-not-the-end-of-the-story-security-and-privacy-issues-in-signal-whatsapp-co
---

## EN

> **Note:** LLM-generated summary based on the listed sources; it may be incomplete, outdated or wrong.

### TL;DR

With end-to-end encryption (E2EE), only the communicating endpoints can read a message, not the servers that deliver it (RFC 9420). Messengers achieve this with a key agreement that works even when the recipient is offline, followed by keys that change with every message, so that a stolen key exposes as little as possible (Marlinspike & Perrin, 2016; Perrin et al., 2025). E2EE protects the content of messages. It does not hide who uses a service or when, and it does not protect a compromised device; research on WhatsApp and Signal has shown that such information can be collected on a large scale (Gegenhuber et al., 2024; Gegenhuber et al., 2025).

### How it works

Two people who have never met need a shared secret, although everything they exchange passes through a server they do not want to trust. The following steps describe the published Signal protocols for two parties and the Messaging Layer Security (MLS) standard for groups.

```text
Bob ──► server:   publishes public keys in advance
Alice ◄── server: fetches Bob's keys ──► computes shared secret (X3DH / PQXDH)
Alice ──► server ──► Bob:  encrypted message + Alice's public keys
                           Bob computes the same secret
Alice ◄──────────────► Bob:  new key for every message (Double Ratchet)
Alice, Bob: compare key fingerprints through another channel
```

#### 1. Key agreement while the recipient is offline

In X3DH (Extended Triple Diffie-Hellman), Bob uploads several public keys to the server beforehand: a long-term identity key, a signed prekey that is replaced regularly, and a supply of one-time prekeys. Alice fetches one set, combines it with her own identity key and a fresh ephemeral key in three or four Diffie-Hellman computations and derives the shared secret from the results. She can send her first encrypted message straight away; Bob computes the same secret when he comes online (Marlinspike & Perrin, 2016).

Its successor PQXDH adds a post-quantum key encapsulation mechanism. This protects against attackers who record messages today in order to decrypt them with a future quantum computer. Mutual authentication, however, still relies on classical cryptography in the current revision (Kret & Schmidt, 2024).

#### 2. A new key for every message: the Double Ratchet

The Double Ratchet combines two mechanisms (Perrin et al., 2025):

- **Symmetric-key ratchet:** each message key is derived from a chain key, which is then replaced by its successor. Since the derivation cannot be reversed, earlier keys cannot be computed from later ones (*forward secrecy*).
- **Diffie-Hellman ratchet:** messages carry new public keys, whose results are mixed into the chain. An attacker who copied the keys once is locked out again after some message exchanges, provided that they only listen (*break-in recovery*, also called post-compromise security).

Revision 4 of the specification (November 2025) adds a post-quantum ratchet that runs in parallel. In this *Triple Ratchet*, an attacker has to break both the elliptic-curve and the post-quantum assumptions (Perrin et al., 2025).

#### 3. Groups: Messaging Layer Security

Many group chats use *sender keys*: each member distributes their own key to all others over the existing two-party channels. This is efficient, but anyone who learns such a key can often read that member's messages indefinitely, and recovering from this takes a number of messages that grows with the square of the group size (RFC 9420).

MLS, an IETF standard since 2023, arranges the members' keys in a tree instead. A key can then be renewed, or a member removed, with a number of ciphertexts that is logarithmic in the group size; the protocol is designed for groups from two to thousands of members (RFC 9420). The architecture separates two services: a delivery service transports messages, and an authentication service confirms which key belongs to whom (RFC 9750).

#### 4. Authentication: whose key is it?

Encryption only helps if the key really belongs to the intended person. Without a check, the parties have no cryptographic guarantee of whom they are communicating with. They can compare the fingerprints of their identity keys through another, trusted channel or scan a QR code; if they do so, a malicious server can still block messages or weaken the forward secrecy of the first message, but cannot read along (Marlinspike & Perrin, 2016).

#### Origin and variants

The idea of continuously renewing Diffie-Hellman keys comes from the OTR protocol (Perrin et al., 2025). X3DH was published in 2016 and PQXDH in 2023; MLS followed as RFC 9420 in July 2023, its architecture as RFC 9750 in April 2025.

### When to use it

- When the operator of a service should not be able to read the content, for example in messaging or calls.
- When stored or intercepted ciphertext must remain protected even if keys are stolen later.
- Not as the only measure when it must remain hidden who communicates with whom, or when the devices themselves are at risk.

### Strengths and limitations

**Strengths**
- Servers involved in delivery cannot read the messages (RFC 9420).
- A key stolen later does not reveal earlier messages, as long as used keys were deleted (Perrin et al., 2025).
- Protocols and specifications are public; PQXDH has been analysed formally with ProVerif and CryptoVerif (Kret & Schmidt, 2024).

**Limitations**
- A compromised device or stolen identity key has devastating consequences for future communication: the attacker can impersonate the person or stay in the conversation as an active intermediary (Perrin et al., 2025).
- Information about the communication remains: in MLS, for example, the group identifier, the number of changes to the group and the message type are visible unless the transport is encrypted as well (RFC 9750).
- Without a comparison of keys, it is not certain who the other party is (Marlinspike & Perrin, 2016).

### Comparison

| Approach | How it differs | Suited for |
|----------|----------------|------------|
| Transport encryption (TLS) | Protects the connection to the server; the server itself sees the content | Websites, [[apis\|APIs]], [[api-authentication\|API authentication]] |
| X3DH / PQXDH + Double Ratchet | Two parties, new key for every message (Perrin et al., 2025) | Direct messages |
| Sender keys | One key per member, distributed to the group; slow recovery after a compromise (RFC 9420) | Simple group chats |
| MLS | Key tree, efficient renewal (RFC 9420) | Large groups |

### In practice

Three findings on widely used messengers show what E2EE leaves open. No encrypted content was read in any of them.

- **Silent pings:** specially crafted messages trigger delivery receipts without the recipient noticing. Anyone who knows a phone number could thus find out when a person is online, whether their screen is on, how many devices they use and with which operating system, and could drain battery and data allowance. WhatsApp and Signal were affected (Gegenhuber et al., 2024).
- **Enumeration of accounts:** WhatsApp lets users check which contacts use the service. Researchers were able to query more than a hundred million phone numbers per hour without effective limits. They also found identical keys on different devices, which points to faulty implementations or fraud. According to the authors, the missing rate limit has since been fixed (Gegenhuber et al., 2025).
- **Inconsistent group chats:** according to the announcement of a talk at the 40th Chaos Communication Congress, a malicious member can show different people different versions of the same group conversation without the app flagging it, for example in order to rig polls. iMessage, Signal, Threema and WhatsApp are named as affected (Judmayer & Gegenhuber, 2026).

For systems with [[large-language-models|language models]], the consequence is that E2EE ends at the endpoint: if an assistant on a server is to process a message, that server becomes an endpoint and sees the plain text.

### Key takeaway

End-to-end encryption reliably protects the content of messages from everyone in between, but neither the devices at the ends nor the information about who communicates when.

### Sources

- Marlinspike, M. & Perrin, T. (2016). *The X3DH Key Agreement Protocol.* Revision 1. [signal.org](https://signal.org/docs/specifications/x3dh/)
- Kret, E. & Schmidt, R. (2024). *The PQXDH Key Agreement Protocol.* Revision 3, first published in 2023. [signal.org](https://signal.org/docs/specifications/pqxdh/)
- Perrin, T., Marlinspike, M. & Schmidt, R. (2025). *The Double Ratchet Algorithm.* Revision 4. [signal.org](https://signal.org/docs/specifications/doubleratchet/)
- Barnes, R. et al. (2023). *The Messaging Layer Security (MLS) Protocol.* RFC 9420. [rfc-editor.org](https://www.rfc-editor.org/rfc/rfc9420)
- Beurdouche, B. et al. (2025). *The Messaging Layer Security (MLS) Architecture.* RFC 9750. [rfc-editor.org](https://www.rfc-editor.org/rfc/rfc9750)
- Gegenhuber, G. K. et al. (2024). *Careless Whisper: Exploiting Silent Delivery Receipts to Monitor Users on Mobile Instant Messengers.* RAID 2025. [arXiv:2411.11194](https://arxiv.org/abs/2411.11194) (abstract)
- Gegenhuber, G. K. et al. (2025). *Hey there! You are using WhatsApp: Enumerating Three Billion Accounts for Security and Privacy.* NDSS 2026. [arXiv:2511.20252](https://arxiv.org/abs/2511.20252) (abstract)
- Judmayer, A. & Gegenhuber, G. (2026). *End-to-End Encryption is not the End of the Story.* Talk, 40C3, 27 December 2026. [media.ccc.de](https://media.ccc.de/v/40c3-2718-end-to-end-encryption-is-not-the-end-of-the-story-security-and-privacy-issues-in-signal-whatsapp-co) (announcement)

## DE

> **Hinweis:** LLM-generierte Zusammenfassung auf Grundlage der angegebenen Quellen; sie kann unvollständig, veraltet oder falsch sein.

### TL;DR

Bei Ende-zu-Ende-Verschlüsselung (E2EE) können nur die kommunizierenden Endpunkte eine Nachricht lesen, nicht die Server, die sie zustellen (RFC 9420). Messenger erreichen das mit einer Schlüsselvereinbarung, die auch funktioniert, wenn die Gegenseite offline ist, und danach mit Schlüsseln, die sich bei jeder Nachricht ändern, damit ein gestohlener Schlüssel möglichst wenig preisgibt (Marlinspike & Perrin, 2016; Perrin et al., 2025). E2EE schützt den Inhalt von Nachrichten. Sie verbirgt nicht, wer einen Dienst wann nutzt, und schützt kein kompromittiertes Gerät; Forschung zu WhatsApp und Signal hat gezeigt, dass sich solche Informationen in großem Umfang sammeln lassen (Gegenhuber et al., 2024; Gegenhuber et al., 2025).

### Funktionsweise

Zwei Personen ohne vorherigen Kontakt brauchen ein gemeinsames Geheimnis, obwohl alles, was sie austauschen, über einen Server läuft, dem sie nicht vertrauen wollen. Die folgenden Schritte beschreiben die veröffentlichten Signal-Protokolle für zwei Beteiligte und den Standard Messaging Layer Security (MLS) für Gruppen.

```text
Bob ──► Server:   hinterlegt vorab öffentliche Schlüssel
Alice ◄── Server: holt Bobs Schlüssel ──► berechnet gemeinsames Geheimnis (X3DH / PQXDH)
Alice ──► Server ──► Bob:  verschlüsselte Nachricht + Alices öffentliche Schlüssel
                           Bob berechnet dasselbe Geheimnis
Alice ◄──────────────► Bob:  neuer Schlüssel für jede Nachricht (Double Ratchet)
Alice, Bob: vergleichen Schlüssel-Fingerprints über einen anderen Kanal
```

#### 1. Schlüsselvereinbarung, während die Gegenseite offline ist

Bei X3DH (Extended Triple Diffie-Hellman) lädt Bob vorab mehrere öffentliche Schlüssel auf den Server: einen langfristigen Identitätsschlüssel, einen signierten Prekey, der regelmäßig ersetzt wird, und einen Vorrat an Einmal-Prekeys. Alice ruft einen Satz ab, verbindet ihn in drei oder vier Diffie-Hellman-Berechnungen mit ihrem eigenen Identitätsschlüssel und einem frischen ephemeren Schlüssel und leitet aus den Ergebnissen das gemeinsame Geheimnis ab. Ihre erste verschlüsselte Nachricht kann sie sofort senden; Bob berechnet dasselbe Geheimnis, sobald er online ist (Marlinspike & Perrin, 2016).

Der Nachfolger PQXDH ergänzt ein Post-Quanten-Verfahren zur Schlüsselkapselung. Das schützt vor Angreifern, die Nachrichten heute aufzeichnen, um sie mit einem künftigen Quantencomputer zu entschlüsseln. Die gegenseitige Authentifizierung beruht in der aktuellen Revision jedoch weiterhin auf klassischer Kryptografie (Kret & Schmidt, 2024).

#### 2. Ein neuer Schlüssel für jede Nachricht: der Double Ratchet

Der Double Ratchet verbindet zwei Mechanismen (Perrin et al., 2025):

- **Symmetrischer Ratchet:** Jeder Nachrichtenschlüssel wird aus einem Kettenschlüssel abgeleitet, der danach durch seinen Nachfolger ersetzt wird. Da sich die Ableitung nicht umkehren lässt, können frühere Schlüssel nicht aus späteren berechnet werden (*Forward Secrecy*).
- **Diffie-Hellman-Ratchet:** Nachrichten enthalten neue öffentliche Schlüssel, deren Ergebnisse in die Kette einfließen. Wer die Schlüssel einmal kopiert hat, ist nach einigen Nachrichtenwechseln wieder ausgesperrt, sofern nur mitgehört wird (*Break-in Recovery*, auch Post-Compromise Security).

Revision 4 der Spezifikation (November 2025) ergänzt einen parallel laufenden Post-Quanten-Ratchet. Bei diesem *Triple Ratchet* müssen Angreifer sowohl die Annahmen zu elliptischen Kurven als auch die Post-Quanten-Annahmen brechen (Perrin et al., 2025).

#### 3. Gruppen: Messaging Layer Security

Viele Gruppenchats nutzen *Sender Keys*: Jedes Mitglied verteilt einen eigenen Schlüssel über die bestehenden Zweierkanäle an alle anderen. Das ist effizient, doch wer einen solchen Schlüssel erfährt, kann die Nachrichten dieses Mitglieds oft unbegrenzt mitlesen, und die Wiederherstellung der Sicherheit erfordert eine Zahl von Nachrichten, die quadratisch mit der Gruppengröße wächst (RFC 9420).

MLS, seit 2023 ein IETF-Standard, ordnet die Schlüssel der Mitglieder stattdessen in einem Baum an. Einen Schlüssel zu erneuern oder ein Mitglied zu entfernen erfordert dann eine Zahl von Chiffraten, die nur logarithmisch mit der Gruppengröße wächst; das Protokoll ist für Gruppen von zwei bis zu Tausenden Mitgliedern ausgelegt (RFC 9420). Die Architektur trennt zwei Dienste: Ein Delivery Service transportiert Nachrichten, ein Authentication Service bestätigt, welcher Schlüssel zu wem gehört (RFC 9750).

#### 4. Authentifizierung: Wem gehört der Schlüssel?

Verschlüsselung hilft nur, wenn der Schlüssel wirklich zur gemeinten Person gehört. Ohne Prüfung besteht keine kryptografische Gewähr, mit wem kommuniziert wird. Die Fingerprints der Identitätsschlüssel lassen sich über einen anderen, vertrauenswürdigen Kanal vergleichen oder per QR-Code prüfen; danach kann ein bösartiger Server zwar noch Nachrichten blockieren oder die Forward Secrecy der ersten Nachricht schwächen, aber nicht mitlesen (Marlinspike & Perrin, 2016).

#### Ursprung und Varianten

Die Idee, Diffie-Hellman-Schlüssel laufend zu erneuern, stammt aus dem OTR-Protokoll (Perrin et al., 2025). X3DH wurde 2016 veröffentlicht, PQXDH 2023; MLS folgte im Juli 2023 als RFC 9420, die Architektur im April 2025 als RFC 9750.

### Wann einsetzen

- Wenn der Betreiber eines Dienstes die Inhalte nicht lesen können soll, etwa bei Nachrichten oder Anrufen.
- Wenn gespeicherte oder abgefangene Chiffrate auch dann geschützt bleiben müssen, wenn später Schlüssel gestohlen werden.
- Nicht als einzige Maßnahme, wenn verborgen bleiben muss, wer mit wem kommuniziert, oder wenn die Geräte selbst gefährdet sind.

### Stärken und Grenzen

**Stärken**
- Die an der Zustellung beteiligten Server können die Nachrichten nicht lesen (RFC 9420).
- Ein später gestohlener Schlüssel verrät keine früheren Nachrichten, sofern benutzte Schlüssel gelöscht wurden (Perrin et al., 2025).
- Protokolle und Spezifikationen sind öffentlich; PQXDH wurde mit ProVerif und CryptoVerif formal analysiert (Kret & Schmidt, 2024).

**Einschränkungen**
- Ein kompromittiertes Gerät oder ein gestohlener Identitätsschlüssel hat verheerende Folgen für die künftige Kommunikation: Angreifer können sich als die Person ausgeben oder aktiv zwischengeschaltet im Gespräch bleiben (Perrin et al., 2025).
- Informationen über die Kommunikation bleiben übrig: Bei MLS sind etwa die Gruppenkennung, die Zahl der Änderungen an der Gruppe und die Nachrichtenart sichtbar, sofern nicht auch der Transport verschlüsselt ist (RFC 9750).
- Ohne Schlüsselvergleich ist nicht sicher, wer die Gegenseite ist (Marlinspike & Perrin, 2016).

### Vergleich

| Ansatz | Unterschiede | Geeignet für |
|----------|----------------|------------|
| Transportverschlüsselung (TLS) | Schützt die Verbindung zum Server; der Server selbst sieht den Inhalt | Websites, [[apis\|APIs]], [[api-authentication\|API-Authentifizierung]] |
| X3DH / PQXDH + Double Ratchet | Zwei Beteiligte, neuer Schlüssel für jede Nachricht (Perrin et al., 2025) | Direktnachrichten |
| Sender Keys | Ein Schlüssel je Mitglied, an die Gruppe verteilt; langsame Erholung nach einer Kompromittierung (RFC 9420) | Einfache Gruppenchats |
| MLS | Schlüsselbaum, effiziente Erneuerung (RFC 9420) | Große Gruppen |

### In der Praxis

Drei Befunde zu verbreiteten Messengern zeigen, was E2EE offenlässt. Verschlüsselte Inhalte wurden dabei in keinem Fall gelesen.

- **Stille Pings:** Speziell gestaltete Nachrichten lösen Zustellbestätigungen aus, ohne dass die angeschriebene Person etwas bemerkt. Wer eine Telefonnummer kennt, konnte so herausfinden, wann jemand online ist, ob der Bildschirm an ist, wie viele Geräte mit welchem Betriebssystem genutzt werden, und konnte Akku und Datenvolumen aufbrauchen. Betroffen waren WhatsApp und Signal (Gegenhuber et al., 2024).
- **Abfrage von Konten:** Bei WhatsApp lässt sich prüfen, welche Kontakte den Dienst nutzen. Forschende konnten mehr als hundert Millionen Telefonnummern pro Stunde abfragen, ohne wirksam begrenzt zu werden. Sie fanden außerdem identische Schlüssel auf verschiedenen Geräten, was auf fehlerhafte Implementierungen oder Betrug hindeutet. Die fehlende Begrenzung ist laut den Autorinnen und Autoren inzwischen behoben (Gegenhuber et al., 2025).
- **Uneinheitliche Gruppenchats:** Laut der Ankündigung eines Vortrags auf dem 40. Chaos Communication Congress kann ein bösartiges Mitglied verschiedenen Personen verschiedene Fassungen desselben Gruppengesprächs zeigen, ohne dass die App darauf hinweist, etwa um Umfragen zu manipulieren. Als betroffen genannt werden iMessage, Signal, Threema und WhatsApp (Judmayer & Gegenhuber, 2026).

Für Systeme mit [[large-language-models|Sprachmodellen]] folgt daraus, dass E2EE am Endpunkt endet: Soll ein Assistent auf einem Server eine Nachricht verarbeiten, wird dieser Server selbst zum Endpunkt und sieht den Klartext.

### Merksatz

Ende-zu-Ende-Verschlüsselung schützt den Inhalt von Nachrichten zuverlässig vor allen dazwischen, nicht aber die Geräte an den Enden und nicht die Information, wer wann kommuniziert.

### Quellen

- Marlinspike, M. & Perrin, T. (2016). *The X3DH Key Agreement Protocol.* Revision 1. [signal.org](https://signal.org/docs/specifications/x3dh/)
- Kret, E. & Schmidt, R. (2024). *The PQXDH Key Agreement Protocol.* Revision 3, zuerst 2023 veröffentlicht. [signal.org](https://signal.org/docs/specifications/pqxdh/)
- Perrin, T., Marlinspike, M. & Schmidt, R. (2025). *The Double Ratchet Algorithm.* Revision 4. [signal.org](https://signal.org/docs/specifications/doubleratchet/)
- Barnes, R. et al. (2023). *The Messaging Layer Security (MLS) Protocol.* RFC 9420. [rfc-editor.org](https://www.rfc-editor.org/rfc/rfc9420)
- Beurdouche, B. et al. (2025). *The Messaging Layer Security (MLS) Architecture.* RFC 9750. [rfc-editor.org](https://www.rfc-editor.org/rfc/rfc9750)
- Gegenhuber, G. K. et al. (2024). *Careless Whisper: Exploiting Silent Delivery Receipts to Monitor Users on Mobile Instant Messengers.* RAID 2025. [arXiv:2411.11194](https://arxiv.org/abs/2411.11194) (Abstract)
- Gegenhuber, G. K. et al. (2025). *Hey there! You are using WhatsApp: Enumerating Three Billion Accounts for Security and Privacy.* NDSS 2026. [arXiv:2511.20252](https://arxiv.org/abs/2511.20252) (Abstract)
- Judmayer, A. & Gegenhuber, G. (2026). *End-to-End Encryption is not the End of the Story.* Vortrag, 40C3, 27. Dezember 2026. [media.ccc.de](https://media.ccc.de/v/40c3-2718-end-to-end-encryption-is-not-the-end-of-the-story-security-and-privacy-issues-in-signal-whatsapp-co) (Ankündigung)
