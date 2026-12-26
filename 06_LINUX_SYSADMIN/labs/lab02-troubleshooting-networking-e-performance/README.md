# 🧪 Lab 02 (Tutorial Guidato): Audit SRE di 60 Secondi — Rete, DNS, Memoria, Inode e Kernel `sysctl`

> **Moduli di riferimento**: [Modulo 02 (Storage)](../../docs/02_Storage_Dischi_Partizioni_LVM_RAID_e_Mount.md), [Modulo 03 (Networking & SSH)](../../docs/03_Linux_Networking_DNS_Firewall_e_SSH_Hardening.md) e [Modulo 04 (Metodo USE & `sysctl`)](../../docs/04_Performance_Troubleshooting_Kernel_Sysctl_e_USE_Method.md).
> **Modalità**: *Learn by Doing* — Eseguirai un vero audit diagnostico completo sul tuo sistema Linux, imparando a interpretare ciascun comando come in un intervento di Incident Response.

---

## 🛠️ Parte 1: Radiografia Performance & Risorse (Metodo USE)

Esegui questi comandi uno alla volta e rispondi alle domande di verifica:

```bash
# 1. Quanti core CPU hai e qual è il Load Average attuale? (Confronta il Load con nproc!)
nproc && uptime

# 2. Quanta RAM è DAVVERO disponibile per nuove app? (Guarda 'available', NON 'free'!)
free -h

# 3. Osserva CPU (us/sy/wa), code processi (r/b) e swap (si/so) per 3 secondi:
vmstat 1 3

# 4. Controlla SIA lo spazio disco in GB (df -hT) SIA gli Inode (df -i)!
df -hT
df -i

# 5. Qual è il limite massimo di File Descriptors aperti per la tua shell attuale?
ulimit -n
```

---

## 🛠️ Parte 2: Radiografia Networking (`iproute2`, `ss`, DNS)

```bash
# 1. Elenco compatto di tutte le interfacce di rete (inclusi i bridge Docker 'docker0' / 'br-*'!)
ip -br addr

# 2. Tabella di routing del kernel (individua la riga 'default via ...' = il tuo Default Gateway!)
ip route

# 3. Quali servizi stanno ascoltando su porte TCP/UDP locali?
ss -tulpn

# 4. Riepilogo globale di tutti i socket TCP (ESTABLISHED, TIME-WAIT, LISTEN):
ss -s

# 5. Controlla l'ordine di risoluzione DNS del tuo OS (/etc/nsswitch.conf) e il resolver (/etc/resolv.conf):
grep hosts /etc/nsswitch.conf
cat /etc/resolv.conf
```

---

## 🛠️ Parte 3: Ispezione Parametri Live del Kernel (`sysctl`)

Leggi i 4 parametri di kernel tuning più importanti per i server di produzione e i nodi Docker/Kubernetes (senza modificare nulla):
```bash
sysctl net.ipv4.ip_forward vm.swappiness net.core.somaxconn fs.file-max
```
* **Domanda di verifica**: Perché `net.ipv4.ip_forward` è impostato a `1` sui nodi su cui gira Docker o Kubernetes? *(Risposta: permette al kernel Linux di inoltrare i pacchetti IP tra le interfacce virtuali `veth`/`docker0` dei container e l'interfaccia fisica dell'host!)*.
