# Lab 02 — OSPFv2 Single-Area, HSRP v2, NAT/PAT e Extended ACL

**Obiettivi CCNA coperti:** Dominio 3 (OSPF, HSRP), Dominio 4 (PAT/NAT Overload), Dominio 5 (Extended ACL).

---

## Topologia di Rete

```text
   [ LAN 192.168.10.0/24 ]  (VIP HSRP: 192.168.10.1)
          /          \
   .2 (Active)     .3 (Standby)
     [ R1 ]          [ R2 ]
       | 10.0.13.0/30   | 10.0.23.0/30
        \              /
         [ R3 - EDGE ] --- G0/2 (203.0.113.2/30) ---> [ ISP / Internet 8.8.8.8 ]
```

---

## Passo 1 — Configurazione HSRP v2 su R1 (Active) e R2 (Standby)

Su **R1**:
```ios
R1(config)# interface GigabitEthernet0/0
R1(config-if)# ip address 192.168.10.2 255.255.255.0
R1(config-if)# standby version 2
R1(config-if)# standby 10 ip 192.168.10.1
R1(config-if)# standby 10 priority 110
R1(config-if)# standby 10 preempt
R1(config-if)# no shutdown
```

Su **R2**:
```ios
R2(config)# interface GigabitEthernet0/0
R2(config-if)# ip address 192.168.10.3 255.255.255.0
R2(config-if)# standby version 2
R2(config-if)# standby 10 ip 192.168.10.1
R2(config-if)# standby 10 priority 90
R2(config-if)# no shutdown
```
**Verifica:** `show standby brief` su R1 deve mostrare State = `Active`, Standby = `192.168.10.3`, Virtual IP = `192.168.10.1`.

---

## Passo 2 — OSPFv2 Single-Area (Area 0) e Default Route Propagation

Configura gli IP sui link punto-punto (`R1 G0/1`: `10.0.13.1/30`, `R3 G0/0`: `10.0.13.2/30`, `R2 G0/1`: `10.0.23.1/30`, `R3 G0/1`: `10.0.23.2/30`) e abilita OSPF:

Su **R1**:
```ios
R1(config)# router ospf 1
R1(config-router)# router-id 1.1.1.1
R1(config-router)# auto-cost reference-bandwidth 10000
R1(config-router)# passive-interface GigabitEthernet0/0
R1(config-router)# network 192.168.10.0 0.0.0.255 area 0
R1(config-router)# network 10.0.13.0 0.0.0.3 area 0
```

Su **R2**:
```ios
R2(config)# router ospf 1
R2(config-router)# router-id 2.2.2.2
R2(config-router)# auto-cost reference-bandwidth 10000
R2(config-router)# passive-interface GigabitEthernet0/0
R2(config-router)# network 192.168.10.0 0.0.0.255 area 0
R2(config-router)# network 10.0.23.0 0.0.0.3 area 0
```

Su **R3 (Edge verso ISP `203.0.113.1`)**:
```ios
R3(config)# ip route 0.0.0.0 0.0.0.0 203.0.113.1
R3(config)# router ospf 1
R3(config-router)# router-id 3.3.3.3
R3(config-router)# auto-cost reference-bandwidth 10000
R3(config-router)# network 10.0.13.0 0.0.0.3 area 0
R3(config-router)# network 10.0.23.0 0.0.0.3 area 0
R3(config-router)# default-information originate
```
**Verifica:** Su R1 esegui `show ip ospf neighbor` (stato `FULL`) e `show ip route ospf` → deve apparire **`O*E2 0.0.0.0/0`** appresa da R3!

---

## Passo 3 — PAT (NAT Overload) su R3

```ios
R3(config)# interface GigabitEthernet0/0
R3(config-if)# ip nat inside
R3(config)# interface GigabitEthernet0/1
R3(config-if)# ip nat inside
R3(config)# interface GigabitEthernet0/2
R3(config-if)# ip nat outside

R3(config)# access-list 10 permit 192.168.10.0 0.0.0.255
R3(config)# ip nat inside source list 10 interface GigabitEthernet0/2 overload
```

---

## Passo 4 — Extended ACL su R1 (Vicino alla Sorgente!)

Requisito di sicurezza: consenti alla LAN `192.168.10.0/24` di navigare su HTTP (`80`), HTTPS (`443`), DNS (`53`) e ping (`icmp`), ma **blocca Telnet (`23`)** verso Internet.

```ios
R1(config)# ip access-list extended LAN_OUT_POLICY
R1(config-ext-nacl)# 10 deny tcp 192.168.10.0 0.0.0.255 any eq 23 log
R1(config-ext-nacl)# 20 permit tcp 192.168.10.0 0.0.0.255 any eq 80
R1(config-ext-nacl)# 30 permit tcp 192.168.10.0 0.0.0.255 any eq 443
R1(config-ext-nacl)# 40 permit udp 192.168.10.0 0.0.0.255 any eq 53
R1(config-ext-nacl)# 50 permit icmp 192.168.10.0 0.0.0.255 any

R1(config)# interface GigabitEthernet0/0
R1(config-if)# ip access-group LAN_OUT_POLICY in
```

---

## Passo 5 — Verifica Finale

1. Ping da un PC LAN verso `8.8.8.8` → deve riuscire.
2. Su R3 esegui `show ip nat translations` → verifica la traduzione `Inside Local -> Inside Global:porta`.
3. Simula un guasto spegnendo `G0/0` su R1 (`shutdown`) → R2 diventa `Active` in HSRP e i PC continuano a pingare `8.8.8.8` senza cambiare gateway!
4. Su R1 esegui `show access-lists` per verificare i contatori di match sulle regole permit/deny.
