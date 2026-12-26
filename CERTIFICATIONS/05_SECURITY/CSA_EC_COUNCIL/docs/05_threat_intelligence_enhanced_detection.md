# Modulo 05 — Enhanced Incident Detection with Threat Intelligence

La **Cyber Threat Intelligence (CTI)** trasforma dati grezzi sulle minacce in informazioni contestualizzate e azionabili (*actionable intelligence*) per migliorare rilevazione, prioritizzazione e risposta nel SOC.

---

## 1. I Quattro Livelli di Threat Intelligence

| Tipo di CTI | Pubblico Target | Orizzonte Temporale | Contenuto Tipico |
| :--- | :--- | :--- | :--- |
| **Strategic** | CISO, Board, Executive | Lungo termine | Trend geopolitici, impatti di business, rischi di settore |
| **Tactical** | SOC Manager, Threat Hunters, Architetti | Medio termine | TTP (Tattiche, Tecniche, Procedure) degli avversari |
| **Operational** | Incident Responders, Tier 2/3 | Breve-medio termine | Dettagli su campagne attive, infrastrutture e obiettivi imminenti |
| **Technical** | SIEM, Firewall, EDR, Analisti Tier 1 | Immediato / Breve | IoC specifici (IP, domini, URL, hash) consumabili via feed |

> **Trappola d'esame**: Non confondere **Tactical** (TTP degli attaccanti, utili per progettare difese e hunting) con **Technical** (IoC grezzi come IP/hash che scadono rapidamente).

---

## 2. Il Ciclo di Vita della Threat Intelligence (Intelligence Lifecycle)

```text
[ 1. Planning & Direction ] -> [ 2. Collection ] -> [ 3. Processing ]
             ^                                              |
             |                                              v
 [ 6. Feedback & Review ]  <- [ 5. Dissemination ] <- [ 4. Analysis ]
```

1. **Planning & Direction:** Definizione dei *Priority Intelligence Requirements (PIR)* in base agli asset critici.
2. **Collection:** Raccolta dati da fonti interne (log SOC, incidenti passati) ed esterne (OSINT, ISAC, feed commerciali).
3. **Processing:** Normalizzazione, deduplica e strutturazione dei dati grezzi (es. in formato STIX).
4. **Analysis:** Valutazione di affidabilità della fonte, rilevanza per l'azienda e correlazione con l'ambiente interno.
5. **Dissemination:** Distribuzione mirata (feed automatici al SIEM, report esecutivi al management).
6. **Feedback:** Verifica dell'efficacia della CTI prodotta per affinare i requisiti futuri.

---

## 3. La Piramide del Dolore (Pyramid of Pain — David Bianco)

Indica quanto è difficile (*doloroso*) per un attaccante cambiare un determinato indicatore una volta che il SOC lo rileva e blocca:

```text
                  /\
                 /  \        TTPs (Tough!)        <- Massima efficacia difensiva
                /----\
               /      \      Tools (Challenging)
              /--------\
             /          \    Network/Host Artifacts (Annoying)
            /------------\
           /              \  Domain Names (Simple)
          /----------------\
         /                  \ IP Addresses (Easy)
        /--------------------\
       /                      \ Hash Values (Trivial) <- Facili da cambiare
      /------------------------\
```

- **Lezione per il SOC:** Basarsi solo su hash e IP (base della piramide) offre protezione effimera. Integrare rilevazioni basate su **artefatti** e **TTP** (vertice) garantisce resilienza a lungo termine.

---

## 4. Standard e Piattaforme CTI: STIX, TAXII, MISP, OpenCTI

| Standard / Tool | Ruolo | Dettagli Chiave per l'Esame |
| :--- | :--- | :--- |
| **STIX** (*Structured Threat Information Expression*) | **Formato / Linguaggio** | Schema standard (JSON in STIX 2.x) per descrivere IoC, campagne, TTP e relazioni tra entità |
| **TAXII** (*Trusted Automated Exchange of Intelligence Information*) | **Protocollo di Trasporto** | Protocollo applicativo su HTTPS per scambiare pacchetti STIX in modalità *Collection* o *Channel* |
| **MISP** | **Threat Sharing Platform** | Piattaforma open-source molto diffusa per raccolta, correlazione e condivisione di IoC tra organizzazioni/ISAC |
| **OpenCTI** | **Knowledge Management TIP** | Piattaforma strutturata su STIX 2.1 per gestire relazioni tra minacce, report e integrazione con SIEM/SOAR |

### Quando usare STIX vs TAXII
- **STIX** risponde a *"Come descrivo la minaccia?"* (contenuto).
- **TAXII** risponde a *"Come trasmetto la descrizione in modo automatizzato?"* (trasporto).

> **Trappola d'esame**: All'esame è frequente trovare domande che scambiano STIX e TAXII. Ricorda: **STIX = Structure** (formato dati), **TAXII = Transport** (il "taxi" che trasporta i dati).

---

## 5. Integrazione CTI nel SOC (TIP + SIEM)

Una **Threat Intelligence Platform (TIP)** aggrega feed multipli, rimuove duplicati, assegna uno *score di confidenza* e inoltra al SIEM solo gli indicatori validati e aggiornati (con *aging/expiration* automatica per evitare falsi positivi dovuti a IP riciclati).

---

## 6. Checklist Rapida Modulo 05
- [ ] Distinguo i 4 tipi di CTI (Strategic, Tactical, Operational, Technical).
- [ ] Conosco l'ordine dei 6 livelli della Pyramid of Pain dal più semplice (Hash) al più difficile (TTP).
- [ ] Non confondo mai STIX (formato) e TAXII (trasporto).
- [ ] Comprendo l'importanza di *confidence scoring* e *indicator expiration* nella TIP per evitare FP nel SIEM.
