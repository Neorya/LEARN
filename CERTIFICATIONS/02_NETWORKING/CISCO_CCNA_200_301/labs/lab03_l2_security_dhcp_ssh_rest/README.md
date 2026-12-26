# Lab 03 — Layer 2 Security (Port Security, DHCP Snooping, DAI), SSHv2 e RESTCONF/JSON

**Obiettivi CCNA coperti:** Dominio 4 (SSH, Syslog, NTP), Dominio 5 (Port Security, DHCP Snooping, DAI), Dominio 6 (REST API, JSON).

---

## Parte A — Layer 2 Hardening su Switch Access (`SW-ACCESS`)

### Passo 1 — Port Security con MAC Sticky e Violazione Restrict
Proteggi le porte utente `F0/1 - 10` consentendo al massimo 2 MAC (PC + Telefono IP) appresi dinamicamente e salvati nella configurazione:

```ios
SW-ACCESS(config)# interface range FastEthernet0/1 - 10
SW-ACCESS(config-if-range)# switchport mode access
SW-ACCESS(config-if-range)# switchport access vlan 10
SW-ACCESS(config-if-range)# switchport port-security
SW-ACCESS(config-if-range)# switchport port-security maximum 2
SW-ACCESS(config-if-range)# switchport port-security mac-address sticky
SW-ACCESS(config-if-range)# switchport port-security violation restrict
```

### Passo 2 — DHCP Snooping e Dynamic ARP Inspection (DAI)
La porta `G0/1` è l'uplink verso il router/server DHCP legittimo (porta **Trusted**); tutte le altre porte sono **Untrusted** di default.

```ios
SW-ACCESS(config)# ip dhcp snooping
SW-ACCESS(config)# ip dhcp snooping vlan 10
SW-ACCESS(config)# no ip dhcp snooping information option

SW-ACCESS(config)# interface GigabitEthernet0/1
SW-ACCESS(config-if)# ip dhcp snooping trust
SW-ACCESS(config-if)# ip arp inspection trust

SW-ACCESS(config)# interface range FastEthernet0/1 - 10
SW-ACCESS(config-if-range)# ip dhcp snooping limit rate 15

SW-ACCESS(config)# ip arp inspection vlan 10
```

**Verifica Layer 2 Security:**
```ios
SW-ACCESS# show port-security
SW-ACCESS# show ip dhcp snooping
SW-ACCESS# show ip dhcp snooping binding
SW-ACCESS# show ip arp inspection vlan 10
```

---

## Parte B — Hardening Management Plane (SSHv2, NTP, Syslog)

Configura gestione remota sicura (disabilitando Telnet) e logging sincronizzato:

```ios
SW-ACCESS(config)# hostname SW-ACCESS
SW-ACCESS(config)# ip domain-name lab.local
SW-ACCESS(config)# username netadmin privilege 15 secret Str0ngP@ss2026!
SW-ACCESS(config)# crypto key generate rsa modulus 2048
SW-ACCESS(config)# ip ssh version 2

SW-ACCESS(config)# access-list 99 permit 10.0.99.0 0.0.0.255
SW-ACCESS(config)# line vty 0 15
SW-ACCESS(config-line)# access-class 99 in
SW-ACCESS(config-line)# login local
SW-ACCESS(config-line)# transport input ssh

SW-ACCESS(config)# ntp server 10.0.99.10
SW-ACCESS(config)# logging host 10.0.99.50
SW-ACCESS(config)# logging trap warnings
SW-ACCESS(config)# service timestamps log datetime msec
```

---

## Parte C — Automazione con RESTCONF e JSON (Cisco IOS-XE / DevNet Sandbox)

### Passo 1 — Abilitazione RESTCONF su IOS-XE
```ios
Router(config)# ip http secure-server
Router(config)# restconf
```

### Passo 2 — Interrogazione di una Interfaccia via REST API (`GET`)
Da una workstation Linux/macOS (o Postman), interroga le interfacce del router con `curl`:

```bash
curl -k -u netadmin:Str0ngP@ss2026! \
  -H "Accept: application/yang-data+json" \
  https://10.0.99.1/restconf/data/ietf-interfaces:interfaces/interface=GigabitEthernet1
```

### Passo 3 — Lettura della Risposta JSON Attesa
```json
{
  "ietf-interfaces:interface": {
    "name": "GigabitEthernet1",
    "description": "UPLINK_CORE",
    "type": "iana-if-type:ethernetCsmacd",
    "enabled": true,
    "ietf-ip:ipv4": {
      "address": [
        {
          "ip": "10.0.99.1",
          "netmask": "255.255.255.0"
        }
      ]
    }
  }
}
```
**Esercizio di comprensione JSON:**
- Quale codice HTTP indica successo? **`200 OK`**.
- Quale verbo HTTP useresti per cambiare solo `"description"`? **`PATCH`**.
- Quale tipo di dato è `"enabled": true`? **Booleano** (senza virgolette).
- Quale tipo di dato è `"address": [ ... ]`? **Array di oggetti JSON**.
