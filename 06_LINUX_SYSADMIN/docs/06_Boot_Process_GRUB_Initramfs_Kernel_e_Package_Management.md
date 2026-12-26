# Modulo 06: Boot Internals (UEFI, Secure Boot, GRUB2, `initramfs`), Moduli Kernel/DKMS, Recovery & Package Internals

> **Livello:** Principal Linux Systems Engineer / Senior SRE
> **Obiettivo:** Padroneggiare l'intera catena crittografica e operativa di avvio di un server Linux (UEFI → Shim/MOK → GRUB2 → Kernel → `initramfs` → `systemd`), diagnosticare e recuperare qualsiasi mancato avvio (`rd.break`, `emergency.target`, `chroot` da Live ISO, GRUB rescue), governare moduli kernel/DKMS e comprendere gli internals di `.deb`/`.rpm` e del dynamic linker ELF (`ld.so`).

---

## 1. La Catena Completa di Boot (UEFI, Secure Boot & `systemd`)

```mermaid
flowchart LR
    UEFI["1. UEFI Firmware\nPOST + NVRAM BootOrder\n(efibootmgr -v)"] --> SHIM["2. Shim (ESP FAT32)\nFirmato MS UEFI CA\nVerifica firma GRUB + MOK"]
    SHIM --> GRUB["3. GRUB2\n(/boot/efi + grub.cfg)\nCarica vmlinuz + initramfs"]
    GRUB --> KRN["4. Kernel Linux\nDecompressione in RAM\nInit hardware + initramfs"]
    KRN --> SW["5. initramfs -> switch_root\nSblocca LUKS/LVM/RAID\nMonta / reale -> PID 1 systemd"]
    SW --> TGT["6. systemd Target\n/etc/fstab + servizi paralleli\nmulti-user.target"]
```

### 1.1 UEFI, ESP e Secure Boot (`efibootmgr` & `mokutil`)
* **ESP (*EFI System Partition*)**: partizione FAT32 montata in `/boot/efi`. A differenza del vecchio MBR (446 byte di codice bootloader), UEFI legge direttamente eseguibili PE/COFF `.efi` dentro `/boot/efi/EFI/<distro>/`.
* **NVRAM Boot Entries**: gestibili da Linux con **`sudo efibootmgr -v`** (mostra `BootOrder`, UUID della partizione ESP e path esatto del file `.efi`).
* **Secure Boot & MOK (*Machine Owner Key*)**: verifica crittografica a catena (Firmware → `shimx64.efi` → `grubx64.efi` → `vmlinuz` → moduli `.ko`). Se attivi Secure Boot e compili un modulo *out-of-tree* (ZFS, NVIDIA, VirtualBox), il kernel rifiuterà di caricarlo (`Required key not available`) finché non firmi il `.ko` e registri la tua chiave pubblica con **`sudo mokutil --import MOK.der`** (confermata fisicamente al reboot nella schermata blu *MOK Manager*).

### 1.2 Analisi Tempi di Boot & Target `systemd`
```bash
systemd-analyze                        # Tempo esatto: firmware + loader + kernel + initrd + userspace
systemd-analyze blame | head -n 15     # Servizi più lenti al boot
systemd-analyze critical-chain         # Catena critica delle dipendenze che ha bloccato il boot
systemd-analyze plot > /tmp/boot.svg   # Grafico SVG temporale completo del boot!

systemctl get-default                  # Target default (sui server: multi-user.target)
sudo systemctl set-default multi-user.target
```

---

## 2. GRUB2, Parametri Kernel & Anatomia Interna di `initramfs`

### 2.1 Parametri Kernel Critici (in `/etc/default/grub` → `GRUB_CMDLINE_LINUX`)
* `root=UUID=... ro`: monta `/` inizialmente in sola lettura per permettere controlli filesystem prima del remount `rw`.
* `console=tty0 console=ttyS0,115200n8`: duplica output di boot e login su **console seriale** (indispensabile su server rack iDRAC/iLO, KVM `virsh console` e VM cloud!).
* `systemd.unit=rescue.target`: modalità singolo utente con filesystem montati e servizi minimi.
* `systemd.unit=emergency.target`: shell di emergenza con solo `/` in sola lettura (`ro`) e zero servizi — **ideale per riparare un `/etc/fstab` rotto!**
* `rd.break` (RHEL/dracut) / `init=/bin/bash` (Debian/Ubuntu): interrompe il boot prima di `systemd` per recovery password `root`.
* `crashkernel=auto`: riserva memoria per **kdump** (cattura un dump completo della RAM in `/var/crash` in caso di Kernel Panic!).

```bash
# Rigenerare GRUB dopo ogni modifica a /etc/default/grub (MAI editare grub.cfg a mano!):
sudo update-grub                                    # Debian / Ubuntu
sudo grub2-mkconfig -o /boot/grub2/grub.cfg         # RHEL / Rocky / Fedora

# Ispezionare cosa c'è dentro un'immagine initramfs (è un archivio cpio compresso!):
lsinitrd /boot/initramfs-$(uname -r).img | head -n 40    # RHEL/Fedora
lsinitramfs /boot/initrd.img-$(uname -r) | head -n 40    # Debian/Ubuntu

# Ricostruire initramfs (obbligatorio dopo cambi RAID mdadm, LUKS crypttab o driver storage!):
sudo update-initramfs -u -k all                     # Debian / Ubuntu
sudo dracut --force --regenerate-all                # RHEL / Rocky / Fedora
```

### 2.2 Procedure di Recovery Reali (Da Sapere a Memoria)
1. **Reset Password `root` via `rd.break` (RHEL / Rocky con SELinux):**
   * Nel menu GRUB premi `e`, aggiungi `rd.break` in fondo alla riga `linux`, poi `Ctrl+X`.
   ```bash
   mount -o remount,rw /sysroot
   chroot /sysroot
   passwd root
   touch /.autorelabel        # VITALE! Altrimenti /etc/shadow perde il contesto SELinux 'shadow_t' e blocca tutti i login!
   exit && exit
   ```
2. **Ripristino Completo da Live ISO (`chroot` + GRUB + `initramfs`):**
   ```bash
   # Attiva eventuali volumi LVM o LUKS prima del mount:
   sudo vgchange -ay
   sudo mount /dev/mapper/vg_sys-lv_root /mnt
   sudo mount /dev/sda2 /mnt/boot && sudo mount /dev/sda1 /mnt/boot/efi
   for d in dev dev/pts proc sys run; do sudo mount --bind /$d /mnt/$d; done
   sudo chroot /mnt
   # Ora sei nel tuo sistema reale: puoi riparare /etc/fstab, reinstallare GRUB o rigenerare initramfs:
   grub-install /dev/sda && update-grub && update-initramfs -u -k all
   exit && sudo umount -R /mnt && sudo reboot
   ```

---

## 3. Kernel Config, Moduli Loadable (LKM) & DKMS

* **Configurazione di compilazione esatta del kernel in uso**: `/boot/config-$(uname -r)` (o `/proc/config.gz`).
* **Parametri runtime dei moduli caricati**: ispezionabili in **`/sys/module/<modulo>/parameters/`** (es. `cat /sys/module/nf_conntrack/parameters/hashsize`).
* **DKMS (*Dynamic Kernel Module Support*)**: ricompila automaticamente moduli *out-of-tree* (OpenZFS, NVIDIA, VirtualBox) a ogni aggiornamento del kernel (`dkms status`).

```bash
uname -r                                            # Release esatta del kernel
lsmod | sort                                        # Moduli caricati + dimensione + dipendenze (Used by)
modinfo overlay                                     # Percorso .ko, versione, firma, parametri configurabili
sudo modprobe -v br_netfilter                       # Carica modulo + dipendenze (usa /lib/modules/$(uname -r)/modules.dep)
sudo modprobe -r usb_storage                        # Scarica modulo se non in uso
```
**Hardening Blacklist (`/etc/modprobe.d/99-hardening.conf`):**
```text
# Usare 'install ... /bin/false' blocca il caricamento anche come dipendenza indiretta!
install cramfs /bin/false
install hfsplus /bin/false
install usb-storage /bin/false
install dccp /bin/false
install sctp /bin/false
```

---

## 4. Package Management Internals (`APT/dpkg` vs `DNF/RPM`) & Dynamic Linker ELF (`ld.so`)

### 4.1 Tabella Operativa Completa (Incluse Ispezione, Integrità & Rollback)
| Operazione | Debian / Ubuntu (`apt` + `dpkg`) | RHEL / Rocky / Fedora (`dnf` + `rpm`) |
| :--- | :--- | :--- |
| **Chi possiede un file sul disco?** | `dpkg -S /usr/sbin/sshd` | `rpm -qf /usr/sbin/sshd` |
| **Quale pacchetto *non installato* fornisce un file?** | `apt-file search bin/dig` | `dnf provides '*/dig'` |
| **Estrai pacchetto senza installarlo** | `dpkg-deb -x pkg.deb /tmp/out` | `rpm2cpio pkg.rpm \| cpio -idmv` |
| **Ispeziona script `preinst`/`postinst` (audit!)** | `dpkg-deb -e pkg.deb /tmp/ctrl` | `rpm -qp --scripts pkg.rpm` |
| **Verifica integrità file installati (forensics!)** | `sudo dpkg --verify` / `debsums -c` | `sudo rpm -Va` *(colonna 3 = `5` → hash modificato!)* |
| **Pinning / blocco versione pacchetto** | `sudo apt-mark hold kubelet` | `sudo dnf versionlock add kubelet` |
| **Cronologia & Rollback aggiornamento** | `/var/log/apt/history.log` | `sudo dnf history` → `sudo dnf history undo <ID>` |
| **Verifica firme GPG dei repository** | `/etc/apt/keyrings/*.gpg` | `/etc/pki/rpm-gpg/` (`rpm -qa gpg-pubkey*`) |

### 4.2 Internals del Dynamic Linker Linux (`ld-linux-x86-64.so.2`)
Quando esegui un binario ELF linkato dinamicamente, il dynamic linker risolve le librerie condivise `.so` in questo **ordine preciso**:
1. `DT_RPATH` nel binario (solo se `DT_RUNPATH` è assente).
2. **`LD_LIBRARY_PATH`** *(ignorato dal kernel sui binari SUID/SGID/Capabilities per impedire hijacking!)*.
3. `DT_RUNPATH` nel binario.
4. Cache binaria **`/etc/ld.so.cache`** (generata da `/etc/ld.so.conf.d/*.conf` lanciando `sudo ldconfig`).
5. Directory di sistema (`/lib64`, `/usr/lib64`).

```bash
ldd /usr/sbin/nginx                                 # Librerie .so risolte live
readelf -d /usr/sbin/nginx | grep -E "NEEDED|RPATH|RUNPATH"
sudo ldconfig -p | grep libssl                      # Cerca nella cache del linker
```
*(Nota sicurezza: mai usare `ldd` su un binario sconosciuto/non fidato perché in alcuni casi invoca il loader ELF! Su binari sospetti usa **`objdump -p <bin> | grep NEEDED`** o **`readelf -d <bin>`**!)*
