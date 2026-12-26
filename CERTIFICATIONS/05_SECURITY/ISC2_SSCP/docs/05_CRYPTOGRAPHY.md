# Dominio 5 — Cryptography (9%)

Il Dominio 5 approfondisce i meccanismi crittografici pratici, la scelta degli algoritmi, le modalità operative dei cifrari a blocchi, l'infrastruttura PKI, i protocolli sicuri e la gestione sicura del ciclo di vita delle chiavi.

---

## 5.1 Concetti Fondamentali della Crittografia

- **Principio di Kerckhoffs**: la sicurezza di un sistema crittografico deve dipendere esclusivamente dalla segretezza della **chiave**, mai dalla segretezza dell'algoritmo (evitare la *Security through Obscurity*).
- **Confusione** (*Confusion*): rende complessa la relazione tra chiave e testo cifrato (ottenuta tramite sostituzione).
- **Diffusione** (*Diffusion*): distribuisce l'influenza di ogni singolo bit di plaintext su molti bit di ciphertext (ottenuta tramite trasposizione/permutazione — *Avalanche Effect*).
- **Work Factor**: stima del tempo e delle risorse computazionali necessarie per violare un algoritmo crittografico.
- **IV (Initialization Vector) / Nonce**: valore casuale o univoco usato per garantire che lo stesso plaintext cifrato con la stessa chiave produca ciphertext diversi. **Mai riutilizzare un nonce/IV** in modalità GCM o CTR!

---

## 5.2 Crittografia Simmetrica vs Asimmetrica

### Cifrari Simmetrici
- **A Blocchi (Block Ciphers)**: cifrano blocchi fissi (es. 128 bit).
  - **AES (Advanced Encryption Standard — Rijndael)**: standard moderno (chiavi 128, 192, 256 bit).
  - *Legacy da evitare*: DES (56 bit), 3DES (deprecato), Blowfish.
- **A Flusso (Stream Ciphers)**: cifrano bit/byte in flusso continuo.
  - **ChaCha20** (abbinato a **Poly1305** per AEAD): velocissimo su CPU senza accelerazione AES-NI (mobile/IoT).
  - *Legacy da evitare*: RC4 (violato).

### Modalità Operative dei Cifrari a Blocchi (Fondamentale!)

| Modalità | Caratteristiche | Sicurezza / Raccomandazione |
| :--- | :--- | :--- |
| **ECB (Electronic Codebook)** | Ogni blocco cifrato indipendentemente con la stessa chiave | **INSICURO**: blocchi identici producono ciphertext identici (preserva pattern visivi) |
| **CBC (Cipher Block Chaining)** | Ogni blocco viene messo in XOR con il ciphertext precedente (usa IV) | Sicuro solo con MAC esterno (*Encrypt-then-MAC*); vulnerabile a *Padding Oracle* se mal implementato |
| **CTR (Counter)** | Trasforma un cifrario a blocchi in uno stream cipher usando un contatore + nonce | Parallelo e veloce; richiede integrità separata |
| **GCM (Galois/Counter Mode)** | **AEAD** (*Authenticated Encryption with Associated Data*): confidenzialità + integrità/autenticità integrate | **RACCOMANDATO** (standard in TLS 1.3, IPsec moderno, WireGuard/ChaCha20-Poly1305) |

### Crittografia Asimmetrica (A Chiave Pubblica)
- **RSA**: basato sulla difficoltà di fattorizzare grandi numeri primi (chiavi minime 2048/3072 bit).
- **ECC (Elliptic Curve Cryptography)**: basato sul logaritmo discreto su curve ellittiche. Offre la stessa sicurezza di RSA 3072 bit con soli **256 bit** (ideale per mobile, IoT e TLS moderno: **ECDHE**, **ECDSA**, **Ed25519**).
- **Diffie-Hellman (DH / ECDHE)**: scambio sicuro di una chiave condivisa su un canale insicuro. La variante effimera (**ECDHE**) garantisce **Perfect Forward Secrecy (PFS)**: anche se la chiave privata del server venisse trafugata in futuro, il traffico passato catturato non potrà essere decifrato.

---

## 5.3 Funzioni di Hash, HMAC e Firme Digitali

- **Proprietà di un buon Hash**: unidirezionale (*pre-image resistance*), resistente alle collisioni (*collision resistance*), effetto valanga.
- **Algoritmi sicuri**: **SHA-2** (SHA-256, SHA-384, SHA-512), **SHA-3 (Keccak)**, **BLAKE3**. Evitare MD5 e SHA-1.
- **Password Hashing**: usare sempre **Salt univoco** + algoritmo *key stretching* (**Argon2id**, **bcrypt**, **scrypt**, **PBKDF2**).
- **HMAC**: autentica il messaggio combinando hash e chiave simmetrica condivisa (integrità + autenticità, **non** fornisce non-ripudio perché entrambi condividono la chiave).
- **Firma Digitale**: `Sign(Hash(msg), PrivKey_Mittente)` $\rightarrow$ verificata con `PubKey_Mittente`. Fornisce **Integrità + Autenticità + Non-Ripudio**.

---

## 5.4 PKI, Protocolli Sicuri e Key Management

### Public Key Infrastructure (PKI)
- **Componenti**: Root CA (offline, protetta in HSM), Intermediate CA, RA, Certificati **X.509 v3**, CSR.
- **Revoca**: **CRL** (lista periodica), **OCSP** (controllo real-time), **OCSP Stapling** (risposta allegata dal server TLS).
- **Certificate Pinning / Certificate Transparency (CT)**: mitigano l'emissione fraudolenta di certificati da CA compromesse.

### Protocolli Crittografici Applicati
- **TLS 1.3 (RFC 8446)**: rimuove algoritmi deboli (RC4, SHA-1, RSA key exchange statico, CBC), riduce l'handshake a **1-RTT**, impone **PFS** (ECDHE) e cipher **AEAD** (AES-GCM, ChaCha20-Poly1305).
- **IPsec**: protegge il traffico a Layer 3 (**AH** solo integrità/autenticità; **ESP** confidenzialità + integrità; modalità **Transport** host-to-host vs **Tunnel** VPN site-to-site; negoziazione chiavi con **IKEv2**).
- **SSHv2**: amministrazione remota sicura (porta 22) con autenticazione a chiave pubblica o certificati SSH.
- **PGP / GPG & S/MIME**: cifratura e firma end-to-end per email e file (PGP usa *Web of Trust*, S/MIME usa PKI X.509).

### Gestione delle Chiavi e Post-Quantum
- **Ciclo di vita chiavi**: Generazione (CSPRNG) $\rightarrow$ Distribuzione sicura $\rightarrow$ Archiviazione (**HSM / TPM / KMS**) $\rightarrow$ Uso & Rotazione periodica $\rightarrow$ Backup/Escrow $\rightarrow$ Revoca & Distruzione (*Zeroization*).
- **Post-Quantum Cryptography (PQC)**: migrazione verso algoritmi NIST resistenti ai computer quantistici (**ML-KEM / Kyber**, **ML-DSA / Dilithium**) per proteggere dati a lunga conservazione.

---

## 5.5 Comandi OpenSSL Operativi e Trappole d'Esame (Dominio 5)

```bash
# Verifica TLS 1.3, cipher suite AEAD, PFS (ECDHE) e OCSP Stapling
openssl s_client -connect api.corp.local:443 -tls1_3 -status -servername api.corp.local

# Verifica catena PKI X.509 v3 (Root + Intermediate + Leaf)
openssl verify -CAfile ca_bundle.pem server.crt

# Calcolo HMAC-SHA256 (Integrità + Autenticità, NO Non-Repudiation)
openssl dgst -sha256 -hmac "shared_secret_key" report.pdf
```

> **Trappole d'Esame Dominio 5**:
> - **HMAC** garantisce integrità e autenticità, ma **NON** fornisce *Non-Repudiation* (serve la **Firma Digitale** con chiave privata del mittente).
> - **AES-GCM** è AEAD (confidenzialità + integrità), ma **riutilizzare lo stesso Nonce/IV** con la stessa chiave compromette totalmente sia la riservatezza sia l'autenticità.
> - **Certificati X.509 moderni**: i browser validano il campo **SAN (Subject Alternative Name)**, non più il solo CN. Vedi [99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md](99_DEEP_DIVE_TECNICO_E_SCENARI_ESAME.md) per configurazioni Nginx/PKI complete.
