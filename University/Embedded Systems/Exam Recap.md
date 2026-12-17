---
course: Embedded Systems
type: exam-recap
tags:
  - embedded-systems
  - exam-recap
created: 2026-12-16
updated: 2026-12-16
index: "[[University/Embedded Systems/Embedded Systems|Embedded Systems]]"
---

# Embedded Systems — Exam Recap

[[University/Embedded Systems/Embedded Systems|Course index]]

Quick-glance recall cues for all **5 studied sections** (**2, 3, 5, 7, and Sensors**). Each topic lists ~8–10 short triggers designed to unlock the full explanation and structure long open-ended exam answers.

**Section index**

1. [[#Section 2 — From Processors to Microcontrollers|Section 2 — From Processors to Microcontrollers]]
2. [[#Section 3 — Design of Hardware Systems|Section 3 — Design of Hardware Systems]]
3. [[#Section 5 — Project Management, DSE & Verification|Section 5 — Project Management, DSE & Verification]]
4. [[#Section 7 — Power and Thermal Management|Section 7 — Power and Thermal Management]]
5. [[#Section 9 — Sensors & MEMS|Section 9 — Sensors & MEMS]]

---

## Section 2 — From Processors to Microcontrollers

### Processor Architectures (CISC, RISC, Superscalar, VLIW & Hybrids)
Source: [[University/Embedded Systems/Notes/2 From processors to microcontrollers-20261026/Microprocessors|Microprocessors]]

- **Two separate axes:** ISA style (**CISC vs. RISC**) vs. Instruction-Level Parallelism (**Scalar vs. Superscalar vs. VLIW**).
- **CISC:** Many complex, **variable-length** instructions; rich addressing modes; combines load + ALU + store in one instruction; compact code, complex decode & deep pipelines; typical IPC $< 1$.
- **RISC:** Few simple, **fixed-length** instructions; **load/store** model (ALU on registers only); many GP registers (fewer memory spills); uniform pipeline, low power; simple scalar IPC $\approx 1$.
- **Superscalar (*implicit / dynamic* ILP):** Multiple execution units (ALUs, BPU, MEM); **hardware** dynamically finds independent instructions and executes **out-of-order**, using a **Reorder Buffer (ROB) + commit stage** to commit in order; IPC $> 1$; high HW complexity & power.
- **EPIC / VLIW (*explicit / static* ILP):** **Compiler** packs independent RISC-like ops into one wide fixed-slot word; simple HW dispatch, **multi-ported register file**, unused slots become **NOPs**; power between simple RISC and superscalar; examples: Itanium, **TI C6000 DSPs**.
- **Overlap reality:** Both CISC and RISC can be scalar or superscalar (e.g., ARM Cortex-M = scalar RISC; Cortex-A = superscalar RISC); Slide 49's columns are simplified archetypes.
- **CISC/RISC hybrid:** Front-end decoder translates legacy **x86 CISC** instructions into RISC-like micro-ops on an internal superscalar RISC core → **backward compatibility + RISC performance**.
- **CISC/VLIW hybrid:** Same backward-compatibility trick over a VLIW engine (e.g., **Transmeta Crusoe**).

### Microprocessors (GPP) vs. Microcontrollers (MCU)
Source: [[University/Embedded Systems/Notes/2 From processors to microcontrollers-20261026/Microprocessors|Microprocessors]], [[University/Embedded Systems/Notes/2 From processors to microcontrollers-20261026/Microcontrollers|Microcontrollers]]

- **Application fields:** GPP = general-purpose computing platforms (PCs, servers, full OS, heterogeneous tasks); MCU = dedicated embedded control, automation, sensing & actuation.
- **Integration:** GPP = CPU only (needs external RAM, storage, chipset, cooling); MCU = **single chip** integrating simpler CPU + **on-chip Flash, SRAM, clock/PLL, GPIO, ADC/DAC, Timers, RTC, Watchdog, DMA, SPI/I2C/UART**.
- **Unit & system cost:** GPP = high chip cost (€ tens–thousands) + high BOM/system cost; MCU = very low unit cost (<€1–few €) + minimal external PCB parts.
- **Computing power:** GPP = GHz, 64-bit, multi-core, superscalar/OoO, multi-level caches, MMU → **high throughput**; MCU = MHz, 8/16/32-bit, simple scalar RISC, little/no cache/MMU → **deterministic real-time response**.
- **Power consumption:** GPP = tens to hundreds of Watts (wall power, active cooling); MCU = mW down to µW in sleep modes (battery-powered, passive cooling).
- **Software Development Toolkits:** GPP = native self-hosted compiling/debugging on the same machine; MCU = **host-target cross-compilation**, vendor IDEs + **HAL/CMSIS**, evaluation boards, and **JTAG/SWD debug probes**.

### Peripheral Protocols: I2C vs. SPI (and UART)
Source: [[University/Embedded Systems/Notes/2 From processors to microcontrollers-20261026/Microcontrollers|Microcontrollers]]

- **I2C wiring:** Always **2 wires** (`SDA` bidirectional data, `SCL` clock) regardless of slave count.
- **SPI wiring:** **$3 + N$ wires** for $N$ slaves — **3 shared** (`MOSI`, `MISO`, `SCK`) + **1 dedicated `SS`/`CS`** selection pin per slave.
- **Duplex:** I2C = **half-duplex** (separate write/read phases joined by **repeated START `Sr`**); SPI = **full-duplex** (**distributed shift register** swapping bits simultaneously on `MOSI`/`MISO`; master clocks out **dummy bytes** to read).
- **Masters & addressing:** I2C = **multi-master**, multi-slave, **in-band 7/10-bit addressing**; SPI = **single-master**, multi-slave, **hardware pin selection (`SS`)**.
- **Speed:** I2C = **100 kbps** (normal) / **400 kbps** (fast), rarely 3.4–5 Mbps; SPI = much faster, **up to ~20 Mbit/s+** (no protocol overhead, push-pull lines; different slaves can use different speeds).
- **Protocol & ACK:** I2C = **START (`S`), address + R/W, per-byte ACK/NACK, STOP (`P`)** → built-in confirmation; SPI = **raw bit shifting**, no built-in ACK/NACK or framing.
- **Clocking:** I2C = single fixed rule (data stable while `SCL` high, changes while `SCL` low); SPI = **4 modes** via **Polarity (`CPOL`)** and **Phase (`CPHA`)** (master & slave must match).
- **Application fields:** I2C = many low/medium-bandwidth sensors, EEPROMs, RTCs (saves pins); SPI = high-throughput/streaming devices (external Flash, SD cards, displays, fast ADCs, industrial state exchange).
- **UART quick reminder:** Point-to-point, **asynchronous** (no shared clock, `TX`/`RX`, optional `RTS`/`CTS` flow control), up to ~1 Mbit/s, framed (`8N1` = 1 start + 8 data + 1 stop).

> [!warning] Watch-out
> In SPI, the dedicated per-slave wire is **Slave Select (`SS`)**, NOT a data wire! `MOSI`, `MISO`, and `SCK` are the 3 shared lines.

### Phase-Locked Loops (PLL) & Clock Synthesis
Source: [[University/Embedded Systems/Notes/2 From processors to microcontrollers-20261026/PLL basics|PLL basics]]

- **Why PLLs in MCUs:** Borrow a fixed external **quartz crystal's (`XTAL`)** rock-solid stability to drive a tunable **VCO** at higher or programmable frequencies (**clock domains**, dynamic frequency scaling).
- **4 core blocks:** **Phase Detector / Comparator** (XOR gate, analog multiplier, or digital PFD) → **Low-Pass Filter (Loop Filter)** → **Amplifier** (DC bias/scaling into VCO linear midpoint) → **VCO** (fed back to phase detector).
- **Role of Low-Pass Filter:** Strips high-frequency switching pulses / sum term ($f_i + f_o$), passing only smooth DC / low-frequency difference ($f_i - f_o$) to steer the VCO.
- **Capture vs. Lock operation:** *Capture* = unlocked loop pulling VCO from free-running $f_o$ toward $f_{\text{in}}$; *Lock* = steady state where **$f_{\text{osc}} = f_{\text{in}}$** with a **constant phase offset $\Delta\phi$** (which produces the steady DC bias proportional to $f_{\text{in}} - f_o$).
- **Capture range vs. Lock range:** Centered around $f_o$; **Capture range** (narrower, limited by LPF blocking high $|f_{\text{in}} - f_o|$) = band where unlocked PLL can acquire lock; **Lock range** (wider, limited by VCO/PD saturation) = band where an already-locked PLL can track $f_{\text{in}}$.
- **Frequency multiplication (`/N`):** Inserting a digital counter `÷ N` in the **feedback path** forces $f_{\text{VCO}}/N = f_{\text{in}} \implies f_{\text{out}} = N \cdot f_{\text{in}}$ (dividing in feedback = multiplying at output).
- **Integer-N synthesizer (`/R` + `/N`):** Reference predivider `/R` + feedback divider `/N` gives $f_{\text{out}} = f_{\text{in}} \cdot \frac{N}{R}$, where **$f_{\text{in}}/R$** sets the **frequency step resolution** without needing a bulky kHz crystal.
- **Multi-modulus prescalers (e.g., 4-modulus `100/101/110/111`):** Small, ultra-fast hardwired front-end divider inside the feedback loop (switched by 2 control bits `Add +1`, `Add +10` from slower programmable counters $N_1, N_2, N_3$) → reaches **very high VCO speeds** while keeping **fine $1 \cdot f_1$ step resolution** via $(100 N_1 + 10 N_2 + N_3)\, f_1$.
- **Other PLL uses:** FM demodulation (output taken from DC voltage $V_d$ after amplifier), FSK demodulation, clock & data recovery (CDR).

### Programmable Timers & Counters
Source: [[University/Embedded Systems/Notes/2 From processors to microcontrollers-20261026/Programmable Timers - introduction|Programmable Timers - introduction]]

- **Timer vs. Counter:** **Same hardware counter register**, different clock source (`C/T` select bit) — **Timer** counts internal periodic MCU clock (measures elapsed time / delays); **Counter** counts **external pin pulses/edges** (counts external events).
- **Prescaler:** Divides input clock before the main counter → **trades timing resolution for longer count range** (e.g., 1 MHz ÷ 1000 = 1 ms ticks).
- **Modulus / Auto-Reload Register (`M` / `ARR`):** Sets custom count period; hardware automatically wraps/reloads at `0` or `ARR` and fires an **overflow/update event** with zero CPU drift (`0..ARR` = `ARR + 1` ticks).
- **Control & reading (e.g., 8051):** `TMOD` (`Gate` for external pin `INT0/INT1` gating, `C/T`, `M1:M0`), `TCON` (`TR0/TR1` run bits, `TF0/TF1` overflow flags), `TH/TL` count bytes; read either current count (stopwatch) or overflow flag.
- **MMIO / SFRs:** CPU ISA needs no special timer instructions—normal load/store/bit instructions access memory-mapped timer registers over the internal bus.
- **Polling vs. Interrupts:** Polling wastes CPU cycles with jittery response; **timer interrupts (ISRs)** give fast, predictable timing while freeing the CPU to work or sleep.
- **Key embedded uses:** **Periodic ticks** (RTOS scheduler, UART baud rate), **hardware peripheral triggering** (timer → **ADC → DMA → RAM** with zero CPU involvement!), **delays** (pushbutton **debouncing**), and **PWM** (motor control).

### Watchdog Timers
Source: [[University/Embedded Systems/Notes/2 From processors to microcontrollers-20261026/Watchdog timers general introduction|Watchdog timers general introduction]]

- **Purpose (COP — Computer Operating Properly):** Detect software hangs/glitches/runaway code and recover autonomously without human intervention (critical in remote IoT).
- **Basic hardware:** Resettable down-counter loaded with **`Initial Value`** on **`Restart`** ("kicking"); if not kicked before reaching **`Terminal Value` (`0`)**, **`Timeout`** fires.
- **Priority of corrective actions:** **(1) Immediately force dangerous outputs (motors, heaters) to fail-safe states** (`Runmode` → `Safemode`), **(2) Restore normal operation** (recovery or reset).
- **Single-stage vs. Multi-stage (2- and 3-stage):** Single-stage triggers immediate `RESET`; **3-stage** cascades sequentially: Stage 1 timeout = **switch outputs to `Safemode` + fire IRQ** (attempt recovery & cancel cascade) → Stage 2 = **NMI** (log crash dump) → Stage 3 = hard **RESET**.
- **Windowed watchdog:** Enforces a **minimum time** before kicking is allowed (kicking too early also triggers reset) → catches **runaway software** stuck in a tight kick loop.
- **Independent & External watchdogs:** Internal WDTs can share the MCU clock or be disabled; **external WDTs** have an independent oscillator, can hard **power-cycle** the MCU/peripherals, and isolate fault monitoring (at extra IC cost/complexity).
- **Smart watchdog:** Dedicated small supervisory MCU (e.g., MSP430) monitoring **both HeartBeat AND communication lines (UART)** so a remote server can force a reset even if a hung MCU keeps toggling heartbeat; guarded by its own simple HW watchdog (e.g., `TPL5010`).
- **Best practices:** **Never disable** the WDT; **never kick blindly in a periodic timer ISR** independent of real software progress checks; verify independent clock; use windowed/external WDT for high robustness.
- **Linux WDT daemon:** User-space daemon kicks HW WDT while checking memory, CPU, processes, temperature, and network (prefers clean SW reboot on failed checks).

### System Boot Sequence & Bootloaders
Source: [[University/Embedded Systems/Notes/2 From processors to microcontrollers-20261026/Boot of a system|Boot of a system]]

- **Hardware startup (universal):** Power-on → Reset held until power rails stabilize → oscillators start & **PLL locks** → first firmware instruction executes.
- **PC vs. MCU boot:** PC = `HW Reset → BIOS (POST) → Bootloader (GRUB) → OS Kernel → Init/Shell/App`; simple bare-metal MCU = `HW Reset → IVT → Startup Code → main()` (no BIOS; RTOS if used is linked inside the same binary).
- **4 Flash/Memory sections:** **`.text`** (executable code), **`.rodata`** (constants — stays in Flash), **`.data`** (initialized non-zero globals — **copied** Flash → RAM), **`.bss`** (zero-initialized globals — **zero-filled** in RAM, not stored in Flash).
- **3 logical parts of `.text`:** **(1) Interrupt Vector Table (IVT)** (`Initial SP` at top of RAM, `Reset_Handler`, peripheral ISRs), **(2) Startup Code** (vendor assembly), **(3) Application Code** (`main()`).
- **4 steps of `Reset_Handler` (Startup code):** (1) Set `MSP` to `__initial_sp`, (2) `SystemInit()` (clocks & PLL), (3) copy `.data` from Flash→RAM & zero-fill `.bss` in RAM, (4) **jump** (`BX`, not call) to `main()`.
- **Linker role:** Assigns final Flash/RAM addresses to both `main.c` and `startup.s` at build time (`__etext`, `__data_start__`, `__bss_start__`, etc.).
- **Bootloader architecture:** Separate first binary at default Flash boot address (has its **own** IVT + startup + `main()`), coexisting with the Application binary (its **own** IVT + startup + `main()`).
- **Handover WITH `VTOR` (e.g., Cortex-M4):** Disable all interrupts & clear pending IRQs → wait for memory ops → write Application IVT address to **`VTOR`** → load App's `SP` → jump to App's `Reset_Handler` (no hardware reset!).
- **Handover WITHOUT `VTOR` (e.g., Cortex-M0):** Disable/clear interrupts → **copy Application IVT from Flash into RAM** → enable **memory remapping** (so `0x00000000` maps to RAM) → load App's `SP` → jump to App's `Reset_Handler`.

### Over-the-Air Firmware Updates (FOTA / OTA)
Source: [[University/Embedded Systems/Notes/2 From processors to microcontrollers-20261026/Over the Air Firmware Update|Over the Air Firmware Update]]

- **Benefits:** Patch security/field bugs remotely (no technician visit), ship faster with core features and add features later, update fleets at scale.
- **Costs & risks:** Extra **Flash** (dual A/B slots + SSBL), **SRAM** (caching), battery/CPU/crypto energy, metered wireless traffic, engineering complexity, **bricking** risk on power loss/corruption, IP theft, rogue firmware injection.
- **SSBL & `ToC`:** **Second-Stage Bootloader (SSBL)** + **Table of Contents (`ToC`)** in shared persistent memory tracks active/backup slots, versions, and update flags; **dual-slot (A/B) partitioning** protects against power failure and supports **rollback** + **anti-downgrade**.
- **SSBL trade-off:** *Minimal SSBL* (only branches to active app) = ultra-reliable, never needs updating, but duplicates radio/OTA stack in every app; *Full SSBL* (runs download + verification) = no duplication, but creates the hard problem of **updating the SSBL itself**.
- **3 Caching strategies (SRAM → Flash):** **No caching** (write every packet straight to Flash → simple, high Flash wear); **Partial / Page caching** (buffer 1 Flash page in SRAM, flush when full → best balance); **Full caching** (buffer entire image in SRAM → minimum Flash wear, limited by small SRAM).
- **Compression trade-off:** Smaller transfers (fewer packets, cheaper metered data, less SRAM) vs. extra CPU time & decompression code size.
- **3 Security pillars:** **Confidentiality** = **symmetric AES-128/256** (shared key, HW-accelerated); **Integrity** = **SHA-256** one-way hash (**digest**); **Authenticity** = **asymmetric digital signature** (server signs digest with **Private Key**, client verifies with **Public Key**, e.g., Micro-ECC).
- **Hash Chain:** Avoids slow per-packet signing — **Packet 0** carries signed digest $H_0$ of Packet 1; **Packet $k$** carries firmware chunk + SHA-256 digest $H_k$ of Packet $k+1$ (server builds chain **backward**, client verifies **forward** cheaply using fast SHA-256!).
- **Hardware support:** On-chip crypto accelerator (AES modes like CCM/GCM, SHA-256/HMAC), **Protected Key Storage**, and **TRNG** (True Random Number Generator for ECC).

> [!warning] Watch-out
> **Symmetric AES** encrypts the firmware packets (confidentiality); **Asymmetric ECC/RSA** signs the digest (authenticity — private key signs, public key verifies)!

### Role of the IDE, Cross-Development & Debugging/Trace
Source: [[University/Embedded Systems/Notes/2 From processors to microcontrollers-20261026/The role of the IDE|The role of the IDE]], [[University/Embedded Systems/Notes/2 From processors to microcontrollers-20261026/More on Breakpoints and watchpoints|More on Breakpoints and watchpoints]]

- **Host vs. Target & Cross-Compilation:** Develop on a powerful x86 **host PC** to produce machine code for a resource-constrained non-x86 **target MCU** (ARM, RISC-V, PIC, DSP).
- **Toolchain chain:** `.c/.s` → Preprocessor → **Cross-Compiler** → Assembler → **Linker** (+ runtime libraries) → `.elf/.bin` → Flasher/Debugger.
- **CMSIS & Software Packs:** **CMSIS** (*Cortex Microcontroller Software Interface Standard*) = ARM's vendor-independent HAL for portable Cortex-M code; Software Packs bundle device support, middleware, templates, and RTOS.
- **Debug probes (PC ↔ MCU):** USB adapters (Keil `ULINK`, IAR `I-jet`, TI `XDS`) bridging host debugger to target via **JTAG** or **SWD** (flash, pause, inspect registers/peripherals).
- **Breakpoints vs. Watchpoints:** **Breakpoint** halts when `PC` hits a code address (SW vs. limited HW breakpoints in Flash); **Watchpoint** halts when a **data memory address** is read/written.
- **Processor Trace & Profiling:** Unlike a breakpoint (frozen snapshot), **Trace** (on-chip **ETB** = Embedded Trace Buffer, or streaming probe like `ULINKpro`) records continuous **execution history, timing, and data accesses** for intermittent real-time bugs & profiling.
- **Virtual targets (before HW exists):** **ISS** (*Instruction Set Simulator*, e.g., `gem5` — CPU instructions only) vs. **FVP** (*Fixed Virtual Platform* — full CPU + memory + peripherals near real speed).
- **Static verification:** Tools like Parasoft / IAR C-STAT check code *without running it* for bugs, code coverage, and safety rules like **MISRA C/C++**.
- **3 IDE ecosystems:** Vendor-specific (**Keil MDK**, **TI CCS**, **MPLAB**, **CodeWarrior**), multi-arch commercial (**IAR**), and open-source/Linux (**GCC/GDB/LTTng** — portable, slower new-MCU support).

---

## Section 3 — Design of Hardware Systems

### COTS + PCB Design Flow, Packaging & Assembly
Source: [[University/Embedded Systems/Notes/3 Design of Hw Systems-20261026/2021 PCB based design|2021 PCB based design]]

- **COTS + PCB trade-off:** *Commercial Off-The-Shelf* ICs mounted on a custom PCB → **low NRE, fast time-to-market, easy testing/prototyping**, cheaper at low/medium volumes; loses on speed, power, size, and IP security.
- **5-stage design flow:** (1) Requirements & COTS selection (packages/footprints) → (2) Schematic capture & simulation (Altium/Eagle) → (3) **Place & Route + DRC** (layers, trace widths, EMI, thermal) → (4) Export **`Gerber` + `Excellon`** drill files → PCB Fabrication → (5) Assembly & Testing.
- **COTS component families:** Passives (R, C, L, connectors, sockets, switches, LEDs), power supply/distribution, converters/filters (ADC/DAC, op-amps, oscillators, power stages), electro-optical, RF, displays, sensors, digital ICs.
- **Mounting & Packages:** **Through-Hole (TH)** (leads through drilled holes — mechanically strong for heavy connectors) vs. **Surface-Mount (SMD)** (denser, lighter → better shock/vibration resistance, automated & cheaper in mass production, concentrated heat & harder rework); families: **SIP/DIP**, **SOP/SOJ/TSOP**, **QFP/CC**, **PGA/BGA** (highest density, needs X-ray/JTAG to inspect).
- **Package materials:** Plastic (cheap, standard) vs. Ceramic/Metal (costly, harsh/aerospace/high-temp reliability).
- **PCB physical stackup:** **Copper** (traces, pads, power/ground planes) + rigid **FR-4 fiberglass-epoxy Core** (or Kapton/Kevlar for **flexible PCBs**) + **Prepreg** (uncured fiberglass-epoxy that melts under heat/pressure to glue & insulate layers, then cures solid).
- **Manufacturing order & Vias:** Etch inner cores → laminate with prepreg & blank outer copper → drill & plate **vias** (**through-hole**, **blind** [outer→inner], **buried** [inner→inner]) → etch outer layers → solder mask.
- **SMT Assembly:** Stencil **solder paste** → **pick-and-place** components onto cold paste → **reflow oven** melts solder onto pads → cool, clean, rework.
- **PCB Testing:** Bare-board opens/shorts electrical continuity, **AOI / X-ray** (for BGAs), **JTAG Boundary-Scan / In-Circuit Testing (ICT)**, and functional test.

### System-on-Chip (SoC), Distributed ES & Interconnects
Source: [[University/Embedded Systems/Notes/3 Design of Hw Systems-20261026/SOC, Distributes ESs, Prototyping platforms|SOC, Distributes ESs, Prototyping platforms]]

- **What an SoC integrates:** Single silicon die combining **uP core(s)**, **memory**, **ASIC accelerators**, **basic peripherals** (timers, I2C/SPI, ADC/DAC, network), and optionally embedded **FPGA** fabric, assembled from **IP cores** (soft/hard).
- **SoC vs. COTS+PCB:** SoC wins on **performance/frequency, power efficiency, tiny size, IP protection, and low unit cost at very high volumes**; loses on **huge NRE cost, long time-to-market, hard verification/testing, and zero post-silicon fixability**.
- **Hierarchical Bus:** Main high-speed system bus connected via **bridges** to slower peripheral buses — classic, simple, but hits contention/scalability limits on large multi-core SoCs.
- **Network-on-Chip (NoC):** Packet-switched **routers/switches** connecting heterogeneous tiles (e.g., 2D mesh) — **highly scalable**, at the cost of **~20–30% HW area/complexity overhead**.
- **Hardware taxonomy (Slide 15):** Non-IC COTS → Analog IC COTS → Digital IC (`Basic COTS`, `Custom ASIC`, `uP [GPP/DSP/ASIP]`, `Programmable Logic [FPGA + soft IPs]`, `SoC [uC/Custom]`).
- **Distributed / Networked ES:** Shift from one centralized ECU to heterogeneous networked nodes (each handling local control/sensing, e.g., automotive, **Wireless Sensor Networks** with dynamic topology & gateway).

### Design for Testability (Scan & BIST) & Prototyping / Emulation
Source: [[University/Embedded Systems/Notes/3 Design of Hw Systems-20261026/SOC, Distributes ESs, Prototyping platforms|SOC, Distributes ESs, Prototyping platforms]]

- **Why SoCs need DFT:** Unlike PCB COTS (tested individually before assembly), SoC modules cannot be physically probed or tested separately before silicon.
- **JTAG (IEEE 1149.1) & TAP Controller:** Standardized test interface; **TAP controller** runs a 3-step shift-register cycle (**shift-in via `TDI` → capture 1 clock → shift-out via `TDO`**).
- **Boundary Scan:** Scan cells on **outer I/O pins only** → tests external PCB traces/solder joints (crucial for BGAs).
- **Full Scan vs. Partial Scan:** **Full Scan** chains *all* internal registers (max fault coverage, high area/routing/time cost); **Partial Scan** chains a *selected subset* (balanced overhead vs. observability).
- **BIST (Built-In Self-Test):** Solves scan's slow speed & external-tester dependency by putting **BIST Controller**, **TPG** (*Test Pattern Generator* — exhaustive/statistical/segmented), and **ORA/TRE** (*Output Response Analyzer*, signature-based) on-chip to test the **UUT** at **full speed**.
- **Why Prototyping / Emulation beats pure HW-SW co-simulation:** Co-simulation lacks models for many COTS parts and is **far too slow** for realistic systems → physical **emulation** on configurable boards shrinks integration risk & time-to-market.
- **Platform types & 2-phase flow:** Software emulation (e.g., STM32 Nucleo), HW/SW emulation, **SoC/ASIC FPGA emulation** (e.g., `proFPGA` up to 12M gates), and application-specific kits; workflow = **Concept → Prototype** (requirements → buy platform → design → build → verify) → **Prototype → Product** (engineer final PCB/SoC).

### IC Hardware Technologies & ASIC vs. FPGA Trade-Offs
Source: [[University/Embedded Systems/Notes/3 Design of Hw Systems-20261026/2021 hardware technologies|2021 hardware technologies]], [[University/Embedded Systems/Notes/3 Design of Hw Systems-20261026/Case study FPGA vs ASIC|Case study FPGA vs ASIC]]

- **Full Custom ASIC:** Every transistor & wire hand-designed → **best speed/power/area**, **highest NRE & longest design time** (only for massive volumes / CPUs / memories).
- **Standard Cell (Semi-Custom ASIC):** Pre-designed logic cell library + automated Place & Route → near-full-custom performance, faster design, still needs a **full mask set** (high NRE).
- **Gate Array (Semi-Custom ASIC):** Pre-fabricated wafer of uncommitted transistors; designer **only customizes the final metal interconnect masks** → lower NRE & faster turnaround, lower density/speed.
- **ASIC vs. ASSP (COTS IC):** Same silicon fabrication, different business model — ASIC is exclusive to one customer (you pay full NRE); **ASSP/COTS** is sold openly so the vendor amortizes NRE across millions of buyers (zero NRE for you).
- **FPGA vs. ASIC trade-off:** **FPGA** = **lowest NRE**, fastest time-to-market, field-reprogrammable, **higher unit cost**, larger area, higher power & lower clock speed (programmability overhead). **ASIC** = **huge NRE**, long turnaround, **lowest unit cost at high volume**, best speed/power/area.
- **Break-even volume rule:** Low/medium volumes or fast-changing standards → **FPGA/COTS**; mass production past break-even or strict power/size/speed budgets → **ASIC**.

### Programmable Logic Evolution (ROM → CPLD → FPGA)
Source: [[University/Embedded Systems/Notes/3 Design of Hw Systems-20261026/2021 hardware technologies|2021 hardware technologies]]

- **3 Programming technologies:** **One-time** (fuse/antifuse — permanent, non-volatile); **Reprogrammable** (EPROM/EEPROM/Flash — non-volatile, instant-on, e.g., GAL/CPLD); **Reconfigurable** (**SRAM** — volatile, reloads bitstream from external Flash at boot, reconfigurable in-system, e.g., FPGAs).
- **Two-level programmable logic (Sum-of-Products):** **AND plane** (minterms/products) → **OR plane** (sums):
  - **ROM:** Fixed AND (address decoder) + **Programmable OR**.
  - **PLA:** **Programmable AND** + **Programmable OR** (flexible, slower/bigger).
  - **PAL:** **Programmable AND** + Fixed OR (faster/simpler).
- **GAL & Output Logic Macrocell (OLMC):** Reprogrammable PAL + output **flip-flop, mux (registered vs. combinational, true vs. inverted), and feedback** → enables **sequential state machines**.
- **CPLD (Global interconnect):** Multiple PAL/GAL blocks linked by one **central global switch matrix** → **uniform, predictable timing**, non-volatile, but doesn't scale to huge gate counts.
- **FPGA (Local & distributed interconnect + multi-level logic):** 2D grid of **CLBs** (**LUTs + flip-flops + muxes**) wired via **short local + long distributed routing channels** and **Programmable Switch Matrices (PSMs)** → scales to **millions of gates**, delay depends on Place & Route.

---

## Section 5 — Project Management, DSE & Verification

### Embedded Design Metrics, Cost Models & Accuracy vs. Fidelity
Source: [[University/Embedded Systems/Slides/5 Project management and DSE-20261212/2020 Intro_Metrics V3 - short.pdf|2020 Intro_Metrics V3 - short.pdf]]

- **Core design metric groups:** **Cost** (NRE + unit cost + adaptability), **Time** (time-to-prototype, time-to-market), **Performance & Physical** (latency, throughput, size/area, power/thermal), and **Dependability** (correctness, reliability, safety, security, testability/observability).
- **NRE vs. Unit Cost:** $\text{Total Cost} = \text{NRE} + \text{Unit Cost} \times \text{Volume}$; high NRE pays off only at high sales volume.
- **Time-to-Market revenue window:** Delayed launch shrinks the market window and permanently cuts peak revenue (triangular revenue-loss model).
- **HW / SW / Comm quality metrics:** HW = die area, transistor count, technology; SW = instruction & data memory footprint, execution time (generic vs. processor-specific estimators); Communication = bus contention/bandwidth; Pipeline = $\text{throughput} = 1 / T_{\text{stage}}$, $\text{latency} = k \cdot T_{\text{stage}}$.
- **3 Technology axes:** **Processor** (GPP → ASIP → Single-purpose HW), **IC** (Full Custom → Semi-custom ASIC → Programmable Logic), and **Design technology** (CAD/synthesis/reuse).
- **Accuracy:** Closeness of estimate $E(D)$ to true measured value $M(D)$ for a *single* design: $A = 1 - \frac{\lvert E(D) - M(D) \rvert}{M(D)}$ (perfect = 1).
- **Fidelity:** **Percentage of correctly predicted *comparisons (rankings)*** between pairs of designs ($E(D_i) > E(D_j) \iff M(D_i) > M(D_j)$).
- **Why Fidelity beats Accuracy in early DSE:** A fast high-level estimator can have **low accuracy** yet **100% fidelity**—all you need during early DSE is the right ranking to eliminate losing designs quickly.
- **Abstraction trade-off:** Moving from early architecture → detailed floorplanning **decreases speed** while **increasing accuracy and fidelity**.

### Design Space Exploration (DSE), Optimal vs. Robust Optimization, DoE & RSM
Source: [[University/Embedded Systems/Slides/5 Project management and DSE-20261212/2020 Many core and DSE v1 short.pdf|2020 Many core and DSE v1 short.pdf]]

- **Platform-based design:** Pre-verified configurable HW platforms tuned at design-time to application constraints = **DSE** (low risk, fast time-to-market).
- **3 Main problems in DSE:** (1) **Combinatorial explosion** of tunable parameters (manual tuning fails → need automatic DSE), (2) **Simulation speed vs. accuracy bottleneck**, (3) **Conflicting Multi-Objective Optimization (MOO)** under constraints.
- **Multi-level simulation:** **Functional** (fastest, coarse) → **Transaction-Accurate / TLM** (middle ground) → **Cycle-Accurate** (slowest, <10 kCyc/s, most accurate).
- **Pareto Front (Pareto dominance):** Set of non-dominated solutions where you **cannot improve one objective without worsening at least one other** (gives designer the optimal trade-off curve).
- **Optimal (Global) solution:** Highest **sharp, narrow peak** of $F(x)$ — best nominal point value, **but fragile** under real-world parameter uncertainty ($x = \mu \pm \sigma$, process/manufacturing variation).
- **Robust solution:** Slightly lower, **wide flat plateau** — **insensitive to small variations in $x$**, maintaining high performance across $x \pm \sigma$.
- **Robust Optimization = 2-objective (Pareto) problem:** **(1) Maximize mean/average value** of $F(x)$ over parameter distribution AND **(2) Minimize standard deviation** of $F(x)$.
- **DoE (*Design of Experiments*):** Statistical sampling plans (**Full/Fractional Factorial $2^k$**, **Central Composite / CCD**, **Box-Behnken**) extracting **main effects** and **factor interactions** from minimal costly simulations (guided by **Effect Hierarchy, Effect Sparsity, Effect Heredity**).
- **RSM (*Response Surface Methodology* / Meta-models):** Fits fast 1st- or 2nd-order polynomial math models to DoE data so optimizers can search thousands of candidates rapidly without re-running slow simulations.

> [!warning] Watch-out
> **Robust optimization** is about **insensitivity to real-world parameter uncertainty ($\mu \pm \sigma$)** (flat plateau: max mean + min std dev)—NOT "approximate due to limited compute time"!

### Development Cycles (V-Model, KPIs) & HW-SW Verification Phases
Source: [[University/Embedded Systems/Slides/5 Project management and DSE-20261212/ES testing and development process.pdf|ES testing and development process.pdf]]

- **Embedded design flow:** Requirements/specs → system architecture & **HW/SW partitioning** → HW/SW design & interfaces → detailed design & implementation → integration/testing → pre/post-production & maintenance.
- **V-Model:** Left descending arm = top-down specification → design → implementation; right ascending arm = bottom-up verification (**Unit → Integration → Functional/System → Acceptance/Operative**), where **each right-side test directly verifies the matching left-side level** (plus Spiral & Contract models; real life iterates backward on bugs).
- **Process maturity (CMMI) & KPIs:** Chaotic Level-1 processes waste effort and are unpredictable; formalized processes cut total effort and improve quality, tracked via **HW/SW KPIs** plotted on **evaluation dashboards** (score + trend).
- **4 Simulatable system elements:** (1) **Embedded SW** (host-compiled vs. target-compiled on emulator), (2) **Processor** (host/faster emulator vs. real target), (3) **Remaining ES HW** (simulated vs. experimental vs. prototype board), (4) **Environment / Plant** (static signal generator vs. dynamic closed-loop simulator vs. real world).
- **Phase 1 — Simulation (Conceptual verification, lowest accuracy, fastest):**
  - **S1 / MT (One-way Model Testing):** Simulated SW only.
  - **SF / MiL (Model-in-the-Loop):** Simulated SW + Simulated Plant (feedback loop; best practice: model environment first, then ES).
  - **RP (Rapid Prototyping):** Experimental SW + HW tested directly in the **real environment**.
- **Phase 2 — Prototyping (Gradually swapping simulated parts for real HW/SW; accuracy ↑):**
  - **SiL 1 (`SW/U`, `SW/I`):** Real/experimental SW on **Host PC** + simulated ES & plant.
  - **SiL 2 (`SW/U`, `SW/I`):** Real **target-compiled SW** on **Target Emulator** + simulated ES & plant.
  - **HiL (`HW/SW/I` → `SI` → `E`):** **Real target SW** on **real target CPU** + experimental/prototype board connected to **simulated plant** (tests HW/SW integration → system integration → environmental conditions).
- **Phase 3 — Pre-Production:** Verify full requirements, legal/safety standards, effort/schedule, reliability (**MTTF/MTTR**), and user acceptance scenarios.
- **Phase 4 — Post-Production:** Production-line validation, first-article inspection, summary checks on every unit + deep random-sample testing + field maintenance.

---

## Section 7 — Power and Thermal Management

### Power vs. Energy, CMOS Power Sources & End of Dennard Scaling
Source: [[University/Embedded Systems/Slides/7 Power and Thermal Management-20261212/1 intro.pdf|1 intro.pdf]], [[University/Embedded Systems/Slides/7 Power and Thermal Management-20261212/2 basics of PM.pdf|2 basics of PM.pdf]]

- **Power vs. Energy vs. Heat:** **Power** ($P = VI$, Watts) drives power delivery, package, and cooling (**TDP**); **Energy** ($E = \int P\, dt$, Joules) drives **battery life** & data-center TCO; **Heat** ($Q = I^2 R t$). **Low power ≠ low energy!**
- **Application trade-offs:** Data centers = High Perf + Low Power (TDP/cooling/TCO wall); Smartphones = High Perf + Low Power + Low Energy; WSNs = Low Power + Low Energy.
- **Total CMOS power:** $P_{\text{total}} = P_{\text{dynamic}} + P_{\text{static}}$.
- **Dynamic Power (switching `0 ↔ 1`):** $P_{\text{dyn}} \approx \alpha C f V_{dd}^2$ — dominated by **switching power** (charging $C_L$) plus minor **internal short-circuit power** (briefly both NMOS & PMOS ON). **Quadratic in $V_{dd}$!**
- **Static Power (always on, even idle):** $P_{\text{stat}} = I_{\text{leak}} V_{dd}$ — dominated by **sub-threshold leakage ($I_{\text{sub}}$)** (grows **exponentially** as $V_T \downarrow$ or $T \uparrow$) plus **gate oxide tunneling leakage ($I_{\text{gate}}$)** and junction leakage.
- **The $V_{dd} / V_T$ Scaling Conflict:** Lowering $V_{dd}$ cuts $P_{\text{dyn}}$ quadratically → slows transistors → lowering $V_T$ recovers speed → **sub-threshold leakage explodes exponentially!**
- **End of Dennard Scaling (~2005, ~45 nm):** $V_{dd}$ hit a ~0.9–1 V floor, static leakage rivaled dynamic power → hit the **Power Wall** → end of single-core clock scaling, shift to **multi-core** and **Dark Silicon**.
- **TDP & Hot Spots:** **TDP** = max sustained Watts the cooler must dissipate (`<5 W` passive embedded → `45–60 W` laptops → `~300 W` servers); uneven power density creates **hot spots** even on low-power chips.

> [!warning] Watch-out
> $P_{\text{dyn}} = \alpha C f V_{dd}^2$ is **quadratic in voltage** (biggest lever!) and only linear in frequency.

### Hardware Power-Saving Knobs & Runtime Techniques
Source: [[University/Embedded Systems/Slides/7 Power and Thermal Management-20261212/3 PM.pdf|3 PM.pdf]]

- **Clock Gating & GALS:** Cuts clock to idle blocks (saves up to ~50% of clock-tree **dynamic power** only; instant wake-up; done automatically by synthesis tools); independent clock domains enable **GALS** (*Globally Asynchronous Locally Synchronous*).
- **Multi-$V_{dd}$ (Voltage Domains):** Run non-critical blocks at lower $V_{dd}$ to save $V_{dd}^2$ dynamic power; requires **unidirectional level shifters** (`High→Low` = easy 2-inverter buffer in Low-V domain; `Low→High` = complex dual-rail circuit in High-V domain needing a `VddL` line) + **parallel timing analysis**.
- **Multi-$V_T$ (MTCMOS):** **Low-$V_T$** (fast, high leakage) **only on timing-critical paths**; **High-$V_T$** (slower, low leakage) on **non-critical paths** → cuts **static leakage** with zero slowdown.
- **Power Gating (Power Domains):** Sleep transistor (fine-grain inside cell or coarse-grain per block) cuts power rail → kills **both static leakage & dynamic power**; requires **isolation cells (clamp-to-0 AND / clamp-to-1 OR)** to stop floating outputs, optional **retention flip-flops / `VRET`** to keep state, and pays **wake-up latency & energy**.
- **Nested domain hierarchy:** **Voltage Domain** (`VDD` / `VRET` regulator) ⊃ **Power Domains** (`ON` / `RETENTION` / `OFF`) ⊃ **Clock Domains** (clock gating).
- **DVFS:** Scales **both $V$ and $f$** to lowest **OPP** (`(V, f)` pair) meeting the deadline (**minimize idle time / slowdown**; $E \propto V^2$).
- **AVS (`SmartReflex`):** Scales **$V$ downward at fixed $f$** (boot-time for **process variation** + continuous runtime for **temperature**) to strip away worst-case voltage margin for free.
- **DPS (*Dynamic Power Switching*):** **Maximize idle time (*race-to-idle*)**—run at high OPP to finish fast, then clock/power-gate during short **app-driven** idle gaps (woken by timers/DMA/IRQs).
- **SLM (*Standby Leakage Management*):** Deep **user-driven** power-gating when no apps run (longer wake-up latency, woken by touch/keys).
- **HW/SW Co-Design:** HW provides sensors (observation), knobs (control), and fast emergency reactions (peak power / fast thermal transients); SW/OS provides policies.

> [!warning] Watch-out
> **Multi-$V_T$ direction:** **Low-$V_T$** = fast / critical paths; **High-$V_T$** = slower / low leakage / non-critical paths!

### ACPI Standardization & Platform Power States
Source: [[University/Embedded Systems/Slides/7 Power and Thermal Management-20261212/4 PM and OS.pdf|4 PM and OS.pdf]]

- **3 Main Goals of ACPI (*Advanced Configuration and Power Interface*):**
  1. **OSPM (*OS-Directed Power Management*):** Shift power control from BIOS/HW to the **OS** (which knows workloads, deadlines, and user activity).
  2. **Standard HW–OS interface:** Decouple OS policies from vendor-specific motherboard wiring.
  3. **Unified platform control:** Manage configuration, power, and thermal states consistently across system, CPU, and peripherals.
- **AML Interpreter:** Motherboard vendors put custom power/thermal methods as **AML bytecode** in BIOS/UEFI; the OS's AML interpreter executes them so generic Linux/Windows ACPI drivers work on any PC.
- **Global states (`G0–G3`):** `G0` Working | `G1` Sleeping | `G2` Soft Off | `G3` Mechanical Off.
- **Sleep states (`S0–S5`):** `S0` Active (`G0`) | `S1–S4` inside `G1` (**`S3` = Suspend to RAM**, **`S4` = Suspend to Disk / Hibernation**) | `S5` Soft Off (`G2`).
- **CPU Idle states (`C0–Cn`, inside `G0/S0`):** `C0` Executing → `C1` Halt (clock-gated) → `C2` Stop-Clock → `C3+` Deep Sleep (cache flushed, power-gated; deeper = lower static power, higher wake-up latency).
- **Performance states (`P0–Pn`, inside `C0` and `D0`):** `P0` max $(V, f)$ down to `Pn` lowest DVFS OPP (trades performance for dynamic power).
- **Device states (`D0–D3`):** `D0` Fully On → `D1/D2` intermediate → `D3` Off.

### Software & Linux OS Power Management
Source: [[University/Embedded Systems/Slides/7 Power and Thermal Management-20261212/4 PM and OS.pdf|4 PM and OS.pdf]]

- **2-Layer Linux design:** **Governor** (policy: *what* state) + **Driver** (mechanism: *how* to switch HW), configured via **ACPI** (x86) or **Device Tree** (`.dts`/`.dtb` static hardware/OPP/power-domain map passed by bootloader on non-discoverable ARM/RISC-V boards) and exposed via **`sysfs`** (`PowerTOP` for profiling).
- **Race-to-Idle vs. Slowdown (DVFS):** Race-to-idle = high peak power/heat, maximizes sleep time (wins if idle leakage is huge & sleep is deep); Slowdown = lower peak power/heat, no wake-up latency (wins when $V^2$ scaling dominates).
- **`cpufreq` (CPU DVFS / P-states) + OPP library:** Governors: `performance`, `powersave`, `userspace`, `ondemand` (jumps with load), `conservative` (ramps gradually), **`schedutil`** (tightly linked to OS scheduler / Energy-Aware Scheduler).
- **`devfreq`:** Same DVFS + governor model for **non-CPU devices** (GPU, memory bus, accelerators).
- **`cpuidle` (CPU C-states):** Invoked by scheduler's *idle task*; governors (`menu`, `ladder`) pick deepest C-state using **entry/exit latency**, **min residency time**, **next timer**, and **PM QoS**.
- **`PM QoS`:** System-wide (CPU-DMA/network latency, throughput) & per-device (resume latency) constraints preventing PM frameworks from picking states that break responsiveness.
- **Tickless kernel (`NO_HZ_IDLE`, `NO_HZ_FULL`):** Stops periodic scheduler ticks when idle (or single-task) so CPUs stay in deep C-states without false wake-ups.
- **`RuntimePM`:** Per-device driver callbacks (`runtime_suspend/resume/idle`) driven by **reference counting** (`pm_runtime_get/put` → suspends at count `0`, resumes at `1`).
- **`GenPD` (*Generic Power Domain*):** Built on `RuntimePM` + Device Tree; powers off an entire physical power domain (`genpd->power_off()`) only when **all** member devices are suspended, powers on when the **first** resumes.
- **System Suspend/Resume (`/sys/power/state`):** `freeze` (Suspend-to-Idle) → `standby` → `mem` (**Suspend-to-RAM / S3**) → `disk` (**Hibernation / S4**: RAM snapshot to disk, boots *restore kernel* to reload snapshot); uses driver hooks (`prepare/suspend/suspend_late/suspend_noirq` + `enable_irq_wake`) + low-level **Clock** and **Regulator** frameworks.

### Thermal Physics, Modeling, Measurement, Cooling & DTM Policies
Source: [[University/Embedded Systems/Slides/7 Power and Thermal Management-20261212/5 Thermal.pdf|5 Thermal.pdf]]

- **Why temperature is critical:** Higher $T$ → **(1) slower transistors** (lower max $f$, forcing higher $V$), **(2) exponential static leakage rise** → **Thermal Runaway** positive feedback loop ($T \uparrow \to I_{\text{leak}} \uparrow \to P \uparrow \to T \uparrow$), and **(3) accelerated silicon aging / lower MTTF** (Arrhenius law: $\text{MTTF} \propto e^{E_a / (kT)}$).
- **Power vs. Thermal:** Tightly coupled, **but not the same**—even a low-power chip can overheat if power density is concentrated into a small **hot spot**.
- **Electro-thermal RC modeling:** Discretizes 3D **Fourier heat equation** into an electrical RC mesh: $T \leftrightarrow V$, $P \leftrightarrow I$, $R_{\text{th}} \leftrightarrow R$, $C_{\text{th}} \leftrightarrow C$ (implemented by tools like `HotSpot`).
- **Physical measurement timeline:** **Design-time** = RC/3D thermal simulation → **Cooling/package prototyping** = **Thermal Test Chip (TTC)** (dummy heater + sensor die testing heatsinks & calibrating models) → **Post-silicon** = **IR Camera** on bare die → **Runtime** = on-chip **PVT / thermal sensors**.
- **Cooling ladder:** **Passive heatsink** (metal fins maximizing surface area, natural convection) → **Active fan** (forced convection) → **Liquid cooling** (liquid carries heat to large remote radiator) → **Evaporative** & **Thermoelectric (Peltier)**.
- **DTM Policies — Threshold & DVFS:** **Stop-and-go** (throttle when $T > T_{\text{max}}$); **DVFS control-loop (PID)** (needs many fine DVFS levels); **Optimization-based** (optimize under $T$/power constraints, fewer DVFS levels); **Hybrid**.
- **DTM Policies — Spatial & Timing:** **Task Migration** (move threads off hot core to cooler core — limited by migration overhead & ineffective if all cores are hot); **Reactive (event-based)** vs. **Proactive (predictive)** control.

### Multiprocessor Power/Thermal/Reliability Toolchain (`HANDS`) & Aging
Source: [[University/Embedded Systems/Slides/7 Power and Thermal Management-20261212/6 Thermal and reliability.pdf|6 Thermal and reliability.pdf]]

- **Reliability & variability drivers:** Aging = **Electromigration**, **Stress Migration** (heat + thermal cycles), **TDDB**, **HCI**, and **NBTI** (PMOS aging from $T$ + **duty cycle**, slowly recovers when powered OFF). Variability = **Time-0 Process Variation** (systematic + random) + **Run-time** (workload, ambient, aging) → need **both design-time DSE + run-time PVT-aware control**.
- **Why standalone tools fail:** No joint performance + power + thermal coupling, ignore **NoC communication power**, and use fixed floorplans.
- **5-stage integrated toolchain (`HANDS` — microarchitectural / cycle-accurate level, NOT RTL!):**
  1. **Performance Simulator (`GEM5` + `Garnet` NoC):** Cycle-accurate activity stats for **cores, memories, AND NoC routers/links**.
  2. **Power & Area Models (`McPAT` for cores/mem + `Orion 2.0` for NoC):** Activity → dynamic + temperature-discretized leakage **Watts** & block areas.
  3. **Flexible Floorplanner (`FloorGen` / `HotFloorplan`):** 2D multi-core layout for thermal-aware floorplan DSE (can explore layouts by remapping power traces **without re-running slow `GEM5`**!).
  4. **Thermal Simulator (`HotSpot`):** Power + floorplan → 2D/3D °C thermal maps; **granularity warning**: coarse core-level averaging can cause **up to ~8 °C error** vs. fine functional-unit granularity.
  5. **Reliability Model:** Computes **MTTF** + **NBTI** (including process variation).
- **2 Critical Feedback Loops:** **(1) Thermal → Power (`HotSpot` → `McPAT`)** updates temperature-dependent leakage per block; **(2) Power/Thermal → Simulator (`GEM5`)** runs live DTM/DPM policies (DVFS, clock-toggling, migration) to measure true performance impact.
- **Simulation cost bottleneck:** `GEM5` dominates runtime (**hours** & GBs RAM for 16–64 cores), while `HotSpot` takes only **~1%** (~10% with thermal coupling); still need milliseconds of simulated time for cache/NoC warm-up.
- **Thermal Coupling & Mitigation:** Lateral silicon heat spillover heats neighboring tiles; **inner cores** trap heat from all 4 sides → **concentric ring-based clock-toggling** (inner ring slower, outer ring faster) flattens thermal gradients & boosts stress-migration MTTF.
- **NBTI Mitigation:** **Input Vector Control (IVC)** during idle, **NBTI-aware scheduling / duty-cycle balancing**, and **proactive power gating** (powering OFF idle functional units lets PMOS transistors enter the **recovery phase**).

---

## Section 9 — Sensors & MEMS

### Ideal vs. Real Sensors & Signal Conditioning
Source: [[University/Embedded Systems/Slides/Sensors basic + optional/2020_Fornaciari_MEMS_Sensors.pdf|2020_Fornaciari_MEMS_Sensors.pdf]]

- **Sensor selection issues:** Measured physics, accuracy, constraints (size, cost, power, reliability), simulation modeling, data-acquisition subsystem, calibration, experimental validation, certification.
- **Ideal sensor:** Perfect straight line through origin ($y = x$ or $y = mx$) — zero offset, infinite linear range, zero noise/error, zero drift.
- **Real sensor — Sensitivity:** Finite slope $y = mx$ (e.g., $1\text{ mV}/^\circ\text{C}$), high/low, or even **negative sensitivity** ($y = -mx + c$).
- **Real sensor — Offset:** Non-zero output at zero input ($y = mx + c$), compensated via op-amp or software.
- **Real sensor — Non-linearity & Limited Linear Range:** Follows curved models ($y = K e^{-ax}$, log/dB) or bends/saturates past its **linearity limit** (max % error in range).
- **Real sensor — Error & Noise:** Constant or **variable error band** (e.g., $300\text{ K} \pm 0.5\text{ K}$), requiring **analog or digital signal conditioning (filtering)**.
- **Real sensor — Reference & Calibration:** Measured relative to a known reference (e.g., dark current, $330\text{ K}$) and drifts over time/temperature → requires **periodic calibration** against a trusted reference.

### MEMS Characteristics, Devices & Benefits over Conventional Technologies
Source: [[University/Embedded Systems/Slides/Sensors basic + optional/2020_Fornaciari_MEMS_Sensors.pdf|2020_Fornaciari_MEMS_Sensors.pdf]], [[University/Embedded Systems/Slides/Sensors basic + optional/Overview of MEMS.pdf|Overview of MEMS.pdf]]

- **Definition:** **MEMS** = *Micro-Electro-Mechanical **Systems*** — not just shrunk machines, but **micro-mechanics + micro-electronics** fabricated together on silicon.
- **4 Main MEMS Categories:**
  1. **Pressure:** **Piezoresistive** (pressure deformation changes resistance) & **Capacitive** (deformation changes capacitance).
  2. **Inertial:** **Accelerometers** (suspended **proof mass + springs**; shift sensed via capacitive electrodes or piezoresistive/piezoelectric strain; 1D/2D/3D) & **Vibratory Gyroscopes** (vibrating suspended mass sensing angular velocity via the **Coriolis effect**).
  3. **Optical:** **DMD** (*Digital Micromirror Device* displays — tilting micromirrors ±10°), optical precision platforms, optical fiber switches.
  4. **RF MEMS:** Switches, variable capacitors (varactors), inductors, low-noise resonators.
- **5 Key Benefits over Conventional Sensors:**
  1. **Batch mass-production & very low cost** (standard IC silicon lithography; follows a Moore's-law scaling trend ~15 years behind CPUs).
  2. **Ultra-small size & tiny weight** (micrometer scale → fits in phones, wearables, tires, medical devices).
  3. **Very low power consumption** (vital for battery-powered IoT / WSNs).
  4. **On-chip integration with microelectronics** (mechanics + signal conditioning/ADC/interface on one die → less noise, higher accuracy, simpler wiring).
  5. **High reliability & shock resistance** (tiny proof mass → tiny inertial forces under shock).
- **Main Application Fields:** **Consumer** (phones, image stabilization, VR, gaming), **Automotive** (airbags, ESC, anti-rollover, TPMS/intelligent tires), **Defense & Aeronautics** (IMUs, UAV/missile guidance), **Industrial** (robotics, stabilization), **Healthcare/Medical**.

### Wireless Sensor Networks (WSNs)
Source: [[University/Embedded Systems/Slides/Sensors basic + optional/2020_Fornaciari_MEMS_Sensors.pdf|2020_Fornaciari_MEMS_Sensors.pdf]]

- **Node anatomy:** Compact battery-powered node combining **MCU** (e.g., TI MSP430), **sensors** (MEMS/ambient/body), **storage**, **low-power radio** (ZigBee / 802.15.4, BLE, Wi-Fi), and **battery / energy harvesting**.
- **Network architecture:** Distributed nodes sense local conditions and forward data node-to-node or to a **WSN Hub / Gateway** for collection, **sensor fusion**, reasoning, and actuation.
- **Key WSN advantages (e.g., Automotive):** Eliminates heavy cabling (lower weight, simpler installation), enables flexible aftermarket/optional features and personalization (TPMS, brakes, steering/dashboard HMI, biomedical V2D).
- **Applications:** Smart homes/cities, environmental monitoring, precision agriculture, industrial predictive maintenance, healthcare (body sensors: ECG, SpO2, accelerometers), defense/security.
