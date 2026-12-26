# Lab 04 — Troubleshooting Multi-Dominio (OSPFv2, IPv6, NAT/ACL, EtherChannel) & Automazione Ansible/RESTCONF

**Obiettivi CCNA coperti:** Dominio 1 (VLSM, IPv6 EUI-64/Link-Local), Dominio 2 (EtherChannel LACP, Trunk Allowed VLAN), Dominio 3 (OSPFv2 Troubleshooting: MTU, Network Type, Passive Interface, IPv6 Static Route), Dominio 4/5 (NAT/ACL Order of Operations), Dominio 6 (Ansible Playbook YAML, RESTCONF JSON, validazione automatizzata).
**Ambiente richiesto:** Qualsiasi shell Linux/WSL/macOS con `python3` (dataset e simulatore di audit generabili in `/tmp/ccna_lab04`) + opzionale Packet Tracer / CML / EVE-NG per l'esecuzione diretta su Cisco IOS.

---

## Scenario Operativo (Simulazione PBQ & Incident Response)

Sei stato chiamato come Network Engineer per risolvere un **disservizio multi-strato** nella sede aziendale (`HQ-CAMPUS`) dopo una finestra di manutenzione notturna. Sono stati rilevati **5 ticket critici**:

```text
               [ ISP: 203.0.113.1/30 ]
                         | G0/1 (ip nat outside)
                     [ R1-EDGE ]  (RID 1.1.1.1)
                         | G0/0 (10.0.12.1/30, MTU 1400?!)
                         |
                     [ R2-CORE ]  (RID 2.2.2.2)
                    /           \
         Po1 (LACP)              G0/2 (2001:db8:20::1/64)
        /                               \
   [ SW1-ACC ]                     [ R3-IPV6-BRANCH ]
   VLAN 10, 20                     fe80::3 / 2001:db8:30::/64
```

1. **Ticket #1 (OSPFv2):** `R1-EDGE` e `R2-CORE` restano bloccati in stato `EXSTART` e la subnet `192.168.10.0/24` non viene raggiunta.
2. **Ticket #2 (NAT + ACL):** Gli host della LAN `192.168.10.0/24` non riescono a raggiungere `8.8.8.8` nonostante `ip nat inside/outside` siano configurati.
3. **Ticket #3 (IPv6 Static Routing):** `R2-CORE` non instrada verso `2001:db8:30::/64` dietro `R3-IPV6-BRANCH` (`fe80::3`).
4. **Ticket #4 (EtherChannel & Trunk):** Su `SW1-ACC` le porte `G0/1-2` verso `R2-CORE` risultano `Stand-alone (I)` in `show etherchannel summary` e la VLAN 20 non passa.
5. **Ticket #5 (Automation RESTCONF/Ansible):** Devi validare un payload JSON RESTCONF e un playbook Ansible YAML per il provisioning automatizzato della nuova VLAN 30 (`VOICE`).

---

## Passo 1 — Generazione del Dataset di Laboratorio in `/tmp/ccna_lab04`

Esegui questo blocco nella tua shell Linux per creare l'intero ambiente di lavoro riproducibile in `/tmp/ccna_lab04` (configurazioni Cisco IOS con bug reali, output `show`, payload RESTCONF JSON e playbook Ansible):

```bash
mkdir -p /tmp/ccna_lab04/{configs_broken,configs_fixed,automation}

cat << 'EOF' > /tmp/ccna_lab04/configs_broken/R1-EDGE.cfg
hostname R1-EDGE
!
interface GigabitEthernet0/0
 description LINK_TO_R2_CORE
 ip address 10.0.12.1 255.255.255.252
 ip mtu 1400
 ip nat inside
 ip ospf 1 area 0
 ip ospf network point-to-point
 no shutdown
!
interface GigabitEthernet0/1
 description WAN_ISP
 ip address 203.0.113.2 255.255.255.252
 ip nat outside
 ip access-group BLOCK_LAN_OUT out
 no shutdown
!
router ospf 1
 router-id 1.1.1.1
 auto-cost reference-bandwidth 10000
 default-information originate
!
ip route 0.0.0.0 0.0.0.0 203.0.113.1
!
ip access-list standard NAT_LAN
 permit 192.168.10.0 0.0.0.255
!
ip nat inside source list NAT_LAN interface GigabitEthernet0/1 overload
!
ip access-list extended BLOCK_LAN_OUT
 10 deny tcp 192.168.10.0 0.0.0.255 any eq 23
 20 permit ip 192.168.10.0 0.0.0.255 any
EOF

cat << 'EOF' > /tmp/ccna_lab04/configs_broken/R2-CORE.cfg
hostname R2-CORE
!
interface GigabitEthernet0/0
 description LINK_TO_R1_EDGE
 ip address 10.0.12.2 255.255.255.252
 ip mtu 1500
 ip ospf 1 area 0
 no shutdown
!
interface GigabitEthernet0/2
 description LINK_TO_R3_IPV6
 ipv6 address 2001:db8:20::1/64
 ipv6 address fe80::2 link-local
 no shutdown
!
router ospf 1
 router-id 2.2.2.2
 auto-cost reference-bandwidth 10000
 passive-interface GigabitEthernet0/0
!
ipv6 route 2001:db8:30::/64 fe80::3
EOF

cat << 'EOF' > /tmp/ccna_lab04/configs_broken/SW1-ACC.cfg
hostname SW1-ACC
!
interface range GigabitEthernet0/1 - 2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10
 channel-group 1 mode passive
!
interface Port-channel 1
 switchport mode trunk
 switchport trunk allowed vlan 10
EOF

cat << 'EOF' > /tmp/ccna_lab04/automation/restconf_interface.json
{
  "ietf-interfaces:interface": {
    "name": "Loopback30",
    "description": "VOICE_MGMT_VLAN30",
    "type": "iana-if-type:softwareLoopback",
    "enabled": true,
    "ietf-ip:ipv4": {
      "address": [
        {
          "ip": "10.30.30.1",
          "netmask": "255.255.255.255"
        }
      ]
    }
  }
}
EOF

ls -la /tmp/ccna_lab04/configs_broken /tmp/ccna_lab04/automation
```

---

## Passo 2 — Analisi Forense delle Configurazioni Guaste

Ispeziona i file in `/tmp/ccna_lab04/configs_broken/` ed elenca tutti gli errori prima di leggere la soluzione:

```bash
grep -nE "mtu|ospf|passive|access-group|ipv6|channel-group|allowed vlan" /tmp/ccna_lab04/configs_broken/*.cfg
```

### Diagnosi dei Bug Inseriti (Root Cause Analysis)

1. **`R1-EDGE.cfg` + `R2-CORE.cfg` (OSPFv2 — 3 bug combinati!):**
   - **Bug 1A (Passive Interface):** Su `R2-CORE`, `passive-interface GigabitEthernet0/0` impedisce l'invio di Hello verso `R1-EDGE`.
   - **Bug 1B (MTU Mismatch):** Su `R1-EDGE`, `ip mtu 1400` contro `ip mtu 1500` su `R2-CORE` → adiacenza bloccata in **`EXSTART`**.
   - **Bug 1C (Network Type Mismatch):** `R1-EDGE` ha `ip ospf network point-to-point`, mentre `R2-CORE` è al default `broadcast` → anche risolvendo MTU, l'SPF non installerebbe le rotte!
2. **`R1-EDGE.cfg` (NAT + ACL Order of Operations):**
   - `BLOCK_LAN_OUT` è applicata **`out` su `G0/1` (outside)** filtrando `192.168.10.0/24`. Poiché il NAT inside-to-outside avviene **prima** della Output ACL, i pacchetti in uscita da `G0/1` hanno già IP sorgente `203.0.113.2`, non fanno match sulla riga 20 e vengono **droppati dall'implicit `deny any`**!
   - **Fix:** Rimuovere `ip access-group BLOCK_LAN_OUT out` da `G0/1` e applicarla **`in` su `G0/0` (`ip nat inside`)**.
3. **`R2-CORE.cfg` (IPv6 Static Routing — 2 bug!):**
   - **Bug 3A:** Manca il comando globale **`ipv6 unicast-routing`**.
   - **Bug 3B:** `ipv6 route 2001:db8:30::/64 fe80::3` usa un **Link-Local** senza specificare l'interfaccia di uscita (`GigabitEthernet0/2`) → comando invalido su Cisco IOS!
4. **`SW1-ACC.cfg` (EtherChannel LACP + Allowed VLAN):**
   - **Bug 4A:** Se entrambi i lati sono `passive` (o se il peer è `passive`), LACP non si attiva → impostare **`channel-group 1 mode active`**.
   - **Bug 4B:** `switchport trunk allowed vlan 10` esclude la VLAN 20 (e 999) → aggiungere `add 20,999` (ovvero `allowed vlan 10,20,999` su `Port-channel 1`).

---

## Passo 3 — Applicazione delle Configurazioni Corrette (Cisco IOS + `/tmp/ccna_lab04/configs_fixed`)

Genera le configurazioni corrette in `/tmp/ccna_lab04/configs_fixed/` (e applicale sui dispositivi se usi CML/Packet Tracer):

```bash
cat << 'EOF' > /tmp/ccna_lab04/configs_fixed/R1-EDGE.cfg
hostname R1-EDGE
!
interface GigabitEthernet0/0
 description LINK_TO_R2_CORE
 ip address 10.0.12.1 255.255.255.252
 ip mtu 1500
 ip nat inside
 ip access-group BLOCK_LAN_OUT in
 ip ospf 1 area 0
 ip ospf network point-to-point
 no shutdown
!
interface GigabitEthernet0/1
 description WAN_ISP
 ip address 203.0.113.2 255.255.255.252
 ip nat outside
 no shutdown
!
router ospf 1
 router-id 1.1.1.1
 auto-cost reference-bandwidth 10000
 default-information originate
!
ip route 0.0.0.0 0.0.0.0 203.0.113.1
!
ip access-list standard NAT_LAN
 permit 192.168.10.0 0.0.0.255
!
ip nat inside source list NAT_LAN interface GigabitEthernet0/1 overload
!
ip access-list extended BLOCK_LAN_OUT
 10 deny tcp 192.168.10.0 0.0.0.255 any eq 23
 20 permit ip any any
EOF

cat << 'EOF' > /tmp/ccna_lab04/configs_fixed/R2-CORE.cfg
hostname R2-CORE
ipv6 unicast-routing
!
interface GigabitEthernet0/0
 description LINK_TO_R1_EDGE
 ip address 10.0.12.2 255.255.255.252
 ip mtu 1500
 ip ospf 1 area 0
 ip ospf network point-to-point
 no shutdown
!
interface GigabitEthernet0/2
 description LINK_TO_R3_IPV6
 ipv6 address 2001:db8:20::1/64
 ipv6 address fe80::2 link-local
 no shutdown
!
router ospf 1
 router-id 2.2.2.2
 auto-cost reference-bandwidth 10000
 passive-interface default
 no passive-interface GigabitEthernet0/0
!
ipv6 route 2001:db8:30::/64 GigabitEthernet0/2 fe80::3
EOF

cat << 'EOF' > /tmp/ccna_lab04/configs_fixed/SW1-ACC.cfg
hostname SW1-ACC
!
interface range GigabitEthernet0/1 - 2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,20,999
 switchport nonegotiate
 channel-group 1 mode active
!
interface Port-channel 1
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,20,999
 switchport nonegotiate
EOF
```

> **Nota CLI fondamentale su `BLOCK_LAN_OUT`:** Oltre a spostare la ACL in ingresso (`in`) su `G0/0`, la riga `20 permit ip any any` assicura che anche il traffico OSPF (`10.0.12.2` → `224.0.0.5`) proveniente da `R2-CORE` su `G0/0` non venga bloccato dalla ACL inbound!

---

## Passo 4 — Script di Audit Automatico e Validazione RESTCONF/JSON

Esegui questo script Python di verifica automatica per controllare che tutti i bug siano stati eliminati e che il payload RESTCONF JSON sia sintatticamente e semanticamente valido:

```bash
cat << 'EOF' > /tmp/ccna_lab04/verify_lab04.py
import json
from pathlib import Path

base = Path("/tmp/ccna_lab04")
r1 = (base / "configs_fixed/R1-EDGE.cfg").read_text()
r2 = (base / "configs_fixed/R2-CORE.cfg").read_text()
sw1 = (base / "configs_fixed/SW1-ACC.cfg").read_text()

checks = [
    ("R1 MTU uniformata a 1500", "ip mtu 1500" in r1 and "ip mtu 1400" not in r1),
    ("R1 ACL spostata inbound su G0/0 (inside)", "ip access-group BLOCK_LAN_OUT in" in r1 and "BLOCK_LAN_OUT out" not in r1),
    ("R2 ipv6 unicast-routing abilitato", "ipv6 unicast-routing" in r2),
    ("R2 IPv6 static route con exit-interface + link-local", "ipv6 route 2001:db8:30::/64 GigabitEthernet0/2 fe80::3" in r2),
    ("R2 OSPF network point-to-point allineato con R1", "ip ospf network point-to-point" in r2),
    ("R2 G0/0 non piu passive-interface", "no passive-interface GigabitEthernet0/0" in r2),
    ("SW1 LACP mode active configurato", "channel-group 1 mode active" in sw1),
    ("SW1 Trunk allowed vlan include 10,20,999", "allowed vlan 10,20,999" in sw1),
]

payload = json.loads((base / "automation/restconf_interface.json").read_text())
iface = payload["ietf-interfaces:interface"]
checks.append(("RESTCONF JSON valido con enabled=True (bool)", iface["enabled"] is True))
checks.append(("RESTCONF IPv4 address e un array", isinstance(iface["ietf-ip:ipv4"]["address"], list)))

failed = 0
for name, ok in checks:
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}")
    if not ok:
        failed += 1

print(f"\nRisultato finale: {len(checks) - failed}/{len(checks)} controlli superati.")
raise SystemExit(failed)
EOF

python3 /tmp/ccna_lab04/verify_lab04.py
```

---

## Checklist di Verifica Finale

- [ ] **OSPFv2 (`show ip ospf neighbor`):** Stato `FULL/-` (nessun DR/BDR perché link `point-to-point`), MTU 1500 su entrambi i lati.
- [ ] **OSPFv2 (`show ip route ospf`):** Su `R2-CORE` compare `O*E2 0.0.0.0/0 [110/1] via 10.0.12.1`.
- [ ] **NAT + ACL (`show access-lists`, `show ip nat translations`):** La ACL `BLOCK_LAN_OUT` incrementa i contatori su `G0/0 in` senza bloccare il traffico OSPF né il traffico PAT tradotto su `G0/1`.
- [ ] **IPv6 (`show ipv6 route static`):** Rotta `S 2001:DB8:30::/64 [1/0] via FE80::3, GigabitEthernet0/2` attiva e pingabile.
- [ ] **EtherChannel (`show etherchannel summary`, `show interfaces trunk`):** `Po1(SU)`, `Gi0/1(P) Gi0/2(P)`, Allowed VLAN `10,20,999`.
- [ ] **Script di Audit:** `python3 /tmp/ccna_lab04/verify_lab04.py` restituisce `10/10 controlli superati` con exit code `0`.
- [ ] **Salvataggio Cisco IOS:** `copy running-config startup-config` eseguito su `R1-EDGE`, `R2-CORE` e `SW1-ACC`.
