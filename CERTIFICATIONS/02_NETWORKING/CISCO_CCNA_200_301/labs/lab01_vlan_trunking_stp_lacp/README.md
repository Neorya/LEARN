# Lab 01 — VLAN, 802.1Q Trunking, EtherChannel LACP, RSTP e Inter-VLAN Routing

**Obiettivi CCNA coperti:** Dominio 2 (Network Access) — VLAN, 802.1Q, Native VLAN, EtherChannel LACP, Rapid PVST+, PortFast, BPDU Guard, Inter-VLAN Routing (Router-on-a-Stick).
**Ambiente consigliato:** Cisco Packet Tracer, Cisco Modeling Labs (CML) o GNS3/EVE-NG.

---

## Topologia di Rete

```text
          [ R1 - Router-on-a-Stick ]
                     | G0/0 (Trunk 802.1Q)
                     |
                  [ SW1 ] (Root Bridge VLAN 10, 20)
                  G0/1 == Port-Channel 1 (LACP) == G0/1
                  G0/2 =========================== G0/2
                  [ SW2 ]
                /         \
       F0/1 (VLAN 10)    F0/2 (VLAN 20)
        [ PC1 ]            [ PC2 ]
   192.168.10.10/24   192.168.20.10/24
```

| VLAN | Nome | Subnet | Gateway (R1) |
| :-: | :--- | :--- | :--- |
| 10 | `VENDITE` | `192.168.10.0/24` | `192.168.10.1` |
| 20 | `IT_ADMIN` | `192.168.20.0/24` | `192.168.20.1` |
| 999 | `NATIVE_UNUSED` | *(Nessun IP)* | — |

---

## Passo 1 — Creazione VLAN e RSTP su SW1 e SW2

Su **entrambi** gli switch (`SW1` e `SW2`):
```ios
enable
configure terminal
vlan 10
 name VENDITE
vlan 20
 name IT_ADMIN
vlan 999
 name NATIVE_UNUSED
exit

spanning-tree mode rapid-pvst
```

Imposta **SW1** come Root Bridge primario per le VLAN 10 e 20 (e SW2 come secondario):
```ios
! Solo su SW1:
SW1(config)# spanning-tree vlan 10,20 root primary

! Solo su SW2:
SW2(config)# spanning-tree vlan 10,20 root secondary
```

---

## Passo 2 — Configurazione EtherChannel LACP e Trunk 802.1Q tra SW1 e SW2

Configura `G0/1` e `G0/2` su **SW1** (modalità `active`) e su **SW2** (modalità `passive` o `active`), quindi configura il trunk sul `Port-channel 1`:

```ios
! Su SW1:
SW1(config)# interface range GigabitEthernet0/1 - 2
SW1(config-if-range)# channel-group 1 mode active
SW1(config-if-range)# exit

SW1(config)# interface Port-channel 1
SW1(config-if)# switchport trunk encapsulation dot1q
SW1(config-if)# switchport mode trunk
SW1(config-if)# switchport trunk native vlan 999
SW1(config-if)# switchport trunk allowed vlan 10,20,999
SW1(config-if)# switchport nonegotiate

! Su SW2 (uguale ma con mode passive per testare negoziazione LACP):
SW2(config)# interface range GigabitEthernet0/1 - 2
SW2(config-if-range)# channel-group 1 mode passive
SW2(config-if-range)# exit

SW2(config)# interface Port-channel 1
SW2(config-if)# switchport trunk encapsulation dot1q
SW2(config-if)# switchport mode trunk
SW2(config-if)# switchport trunk native vlan 999
SW2(config-if)# switchport trunk allowed vlan 10,20,999
SW2(config-if)# switchport nonegotiate
```

---

## Passo 3 — Porte di Accesso, PortFast e BPDU Guard su SW2

```ios
SW2(config)# interface FastEthernet0/1
SW2(config-if)# switchport mode access
SW2(config-if)# switchport access vlan 10
SW2(config-if)# spanning-tree portfast
SW2(config-if)# spanning-tree bpduguard enable

SW2(config)# interface FastEthernet0/2
SW2(config-if)# switchport mode access
SW2(config-if)# switchport access vlan 20
SW2(config-if)# spanning-tree portfast
SW2(config-if)# spanning-tree bpduguard enable
```

---

## Passo 4 — Uplink Trunk su SW1 e Router-on-a-Stick su R1

Su **SW1** (porta verso R1, es. `G0/24`):
```ios
SW1(config)# interface GigabitEthernet0/24
SW1(config-if)# switchport trunk encapsulation dot1q
SW1(config-if)# switchport mode trunk
SW1(config-if)# switchport trunk native vlan 999
SW1(config-if)# switchport trunk allowed vlan 10,20,999
SW1(config-if)# switchport nonegotiate
```

Su **R1**:
```ios
R1(config)# interface GigabitEthernet0/0
R1(config-if)# no shutdown

R1(config)# interface GigabitEthernet0/0.10
R1(config-subif)# encapsulation dot1Q 10
R1(config-subif)# ip address 192.168.10.1 255.255.255.0

R1(config)# interface GigabitEthernet0/0.20
R1(config-subif)# encapsulation dot1Q 20
R1(config-subif)# ip address 192.168.20.1 255.255.255.0

R1(config)# interface GigabitEthernet0/0.999
R1(config-subif)# encapsulation dot1Q 999 native
```

---

## Passo 5 — Verifica Finale e Troubleshooting

1. **Verifica EtherChannel:** Su SW1 esegui `show etherchannel summary` → devi vedere `Po1(SU)` e `Gi0/1(P) Gi0/2(P)`.
2. **Verifica Trunk:** `show interfaces trunk` → Native VLAN = `999`, Allowed = `10,20,999`.
3. **Verifica RSTP:** `show spanning-tree vlan 10` su SW1 → deve riportare *"This bridge is the root"*.
4. **Test End-to-End:** Da `PC1` (`192.168.10.10`, GW `192.168.10.1`) esegui `ping 192.168.20.10` (`PC2`). Il ping deve avere successo!
5. **Salvataggio (obbligatorio all'esame!):** Su tutti i dispositivi esegui `copy running-config startup-config`.
