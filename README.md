# BYPASS CTF Write-ups

Write-ups and solving code for **82 solved challenges** across 10 categories.

**Full write-up as one PDF:** [`writeup/BYPASS_CTF_Writeup.pdf`](writeup/BYPASS_CTF_Writeup.pdf)

## Summary

| Category | Solved | Points |
|---|---:|---:|
| [OSINT](#osint) | 9 | 1550 |
| [Forensics](#forensics) | 17 | 2600 |
| [Cryptography](#cryptography) | 16 | 2700 |
| [Reverse Engineering](#reverse-engineering) | 8 | 1400 |
| [Miscellaneous](#miscellaneous) | 13 | 2200 |
| [Steganography](#steganography) | 8 | 1250 |
| [Hardware](#hardware) | 4 | 750 |
| [Pwn](#pwn) | 3 | 350 |
| [Web](#web) | 3 | 600 |
| [Sanity](#sanity) | 1 | 101 |
| **Total** | **82** | **13501** |

## Repository layout

```
<category>/<challenge>/README.md   the write-up
<category>/<challenge>/*           the solving code, where it was saved
writeup/                           the combined PDF and its LaTeX build
```

Each challenge has its own folder: `README.md` is the write-up, and the files beside it are the solving code, unchanged. Helper files are shared across some challenges and the paths are the ones used while solving, so the code is a record of the solve and not a one-command rerun. Challenge files and downloaded data are not included. Where no code was saved, the folder holds only the write-up.

## Challenges

### OSINT

| Challenge | Points | Flag |
|---|---:|---|
| [Overlook Milepost](osint/overlook-milepost/) | 100 | `BYPASS_CTF{7h3_r04d_83nd5_70w4rd_h0m3}` |
| [Sable Waypoint](osint/sable-waypoint/) | 200 | `BYPASS_CTF{sable_waypoint_8b7d50e9025cd3bed12be7d41c92d9e6}` |
| [Aster Meridian](osint/aster-meridian/) | 250 | `BYPASS_CTF{aster_meridian_4736c9080580fed527069271c3a36b3f}` |
| [Greedy Admins?](osint/greedy-admins/) | 150 | `BYPASS_CTF{make.me.richh@fam}` |
| [What Silence Conceals](osint/what-silence-conceals/) | 100 | `BYPASS_CTF{Bruce_Culbreath_2024_USA}` |
| [Echoes of the Old World](osint/echoes-of-the-old-world/) | 250 | `BYPASS_CTF{John_&_Mary}` |
| [Jackson's Lost Patrol](osint/jacksons-lost-patrol/) | 150 | `BYPASS_CTF{7h3_5n0w_k3p7_0ur_53cr37}` |
| [Left Behind](osint/left-behind/) | 250 | `BYPASS_CTF{Dighe_08012024}` |
| [Quarantine Zone Perimeter](osint/quarantine-zone-perimeter/) | 100 | `BYPASS_CTF{JV4G+Q2}` |

### Forensics

| Challenge | Points | Flag |
|---|---:|---|
| [Firefly Darkroom](forensics/firefly-darkroom/) | 150 | `BYPASS_CTF{wh47_7h3_l19h7_l3f7_83h1nd}` |
| [Boston Ash Archive](forensics/boston-ash-archive/) | 150 | `BYPASS_CTF{c1nd3r5_c4nn07_8ury_7ru7h}` |
| [The Silence of Fireflies](forensics/the-silence-of-fireflies/) | 150 | `BYPASS_CTF{YOU_CAN_TRUST_SPECTRO}` |
| [Mercy's Last Resonance](forensics/mercys-last-resonance/) | 150 | `BYPASS_CTF{7h3_r3pl4y_4w4k35_wh47_7h3_w0rld_f0r907}` |
| [Firefly Radio Silence](forensics/firefly-radio-silence/) | 150 | `BYPASS_CTF{7h3_57471c_l34rn3d_70_51n9}` |
| [Quarantine Ward Six](forensics/quarantine-ward-six/) | 100 | `BYPASS_CTF{7h3_d00r5_cl053d_47_d4wn}` |
| [WLF Courier Intercept](forensics/wlf-courier-intercept/) | 100 | `BYPASS_CTF{7h3_3mp7y_ch4nn3l_r3m41n5}` |
| [A Photograph for Sarah](forensics/a-photograph-for-sarah/) | 100 | `BYPASS_CTF{4_m3m0ry_7h3_w0rld_c4nn07_3r453}` |
| [Ashen Testament](forensics/ashen-testament/) | 200 | `BYPASS_CTF{ashen_testament_f2bb92ca22d2d6683f745cf3da6b7e86}` |
| [FEDRA Blackout Logs](forensics/fedra-blackout-logs/) | 150 | `BYPASS_CTF{7h3_c17y_n3v3r_w0k3}` |
| [Joel's Tuning Fork](forensics/joels-tuning-fork/) | 100 | `BYPASS_CTF{qu137_57r1n95_571ll_51n9}` |
| [Last Light Dispatch](forensics/last-light-dispatch/) | 200 | `BYPASS_CTF{last_light_dispatch_bc8fe783552f2afacf5b184c5fdb749d}` |
| [Palimpsest Index](forensics/palimpsest-index/) | 250 | `BYPASS_CTF{palimpsest_index_3728eedc6adafdd0ff6359cb547e105e}` |
| [Seattle Subway Echo](forensics/seattle-subway-echo/) | 150 | `BYPASS_CTF{7h3_w4ll5_wh15p3r_84ck}` |
| [WLF Midnight Dispatch](forensics/wlf-midnight-dispatch/) | 150 | `BYPASS_CTF{4_fr3qu3ncy_c4rr13d_h0p3}` |
| [Crosstalk](forensics/crosstalk/) | 200 | `BYPASS_CTF{dns_txid_br34dcrumb_n0_s1gn4tur3_cr0ss_4rt1f4ct}` |
| [Greyhaven: The Last Evacuation](forensics/greyhaven-the-last-evacuation/) | 150 | `BYPASS_CTF{RUN-19B7067568_ACK-59B72360AA_AK-6D62D1450D_CL-0B39B69950}` |

### Cryptography

| Challenge | Points | Flag |
|---|---:|---|
| [When the Network Went Dark](cryptography/when-the-network-went-dark/) | 200 | `BYPASS{the_infection_outlived_the_network_bb44fd920c4bb893a5893dbd70065310}` |
| [Obsidian Lattice](cryptography/obsidian-lattice/) | 200 | `BYPASS_CTF{obsidian_lattice_585116ffe1087faf5185db9c00b2f23a}` |
| [The Broken Compass](cryptography/the-broken-compass/) | 150 | `BYPASS_CTF{IT_WAS_TURNING_GRILLE_CIPHER_007}` |
| [Cordyceps Transmission](cryptography/cordyceps-transmission/) | 150 | `BYPASS_CTF{4_wh15p3r_5urv1v3d_7h3_5p0r35}` |
| [Salt Lake Cipher](cryptography/salt-lake-cipher/) | 150 | `BYPASS_CTF{7h3_7ru7h_5urv1v35_7h3_f1r3}` |
| [The Vaccine Courier](cryptography/the-vaccine-courier/) | 100 | `BYPASS_CTF{50m3wh3r3_83y0nd_7h3_w4ll}` |
| [Ferrite Cathedral](cryptography/ferrite-cathedral/) | 250 | `BYPASS_CTF{ferrite_cathedral_37dce52831380bc71f42511bdab8c12c}` |
| [Forbidden Signal](cryptography/forbidden-signal/) | 150 | `BYPASS_CTF{053407e2800721e405e47803e978b8a6}` |
| [Half a Key](cryptography/half-a-key/) | 150 | `BYPASS_CTF{c0ppersm1th_sees_th3_h4lf_y0u_h1d}` |
| [Number Station](cryptography/number-station/) | 200 | `BYPASS_CTF{sm00th_ord3rs_sp1ll_th3_wh0le_s3cr3t}` |
| [Palimpsest](cryptography/palimpsest/) | 150 | `BYPASS_CTF{the_quill_remembers_which_way_it_last_turned}` |
| [The Last Ration](cryptography/the-last-ration/) | 200 | `BYPASS{the_last_ration_off_western_avenue_8d168f7023313690cb5ae2066e48d87c}` |
| [Vantage](cryptography/vantage/) | 200 | `BYPASS_CTF{4ff1n3_c1ph3r_f4k3_sb0x_l1n34r_br34k_129_qu3r13s}` |
| [Marlene's Ledger](cryptography/marlenes-ledger/) | 100 | `BYPASS_CTF{m3rcy_w45_n3v3r_4_num83r}` |
| [Firefly Archive](cryptography/firefly-archive/) | 200 | `BYPASS_CTF{second_order_descent_7497eb5d25611640406119fd7a02f154}` |
| [The Shifting Transmission](cryptography/the-shifting-transmission/) | 150 | `BYPASS_CTF{ashes_remember_every_footstep_through_the_snow}` |

### Reverse Engineering

| Challenge | Points | Flag |
|---|---:|---|
| [Clockwork Requiem](reverse-engineering/clockwork-requiem/) | 250 | `BYPASS_CTF{clockwork_requiem_f38c7f1ac5e4b2e2c79f95b27d2120c6}` |
| [Hollow Automaton](reverse-engineering/hollow-automaton/) | 200 | `BYPASS_CTF{hollow_automaton_02be89f94ee7acaa85671ca7c3b50e9f}` |
| [Jackson Gatekeeper](reverse-engineering/jackson-gatekeeper/) | 100 | `BYPASS_CTF{7h3_l47ch_k3p7_175_pr0m153}` |
| [Pittsburgh Checkpoint](reverse-engineering/pittsburgh-checkpoint/) | 150 | `BYPASS_CTF{7h3_8r0k3n_9473_r3m3m83r5}` |
| [The Machine That Never Ran](reverse-engineering/the-machine-that-never-ran/) | 250 | `BYPASS_CTF{the_machine_that_never_ran_remembers_who_moved_first}` |
| [Emergency Interlock](reverse-engineering/emergency-interlock/) | 100 | `BYPASS_CTF{0n3_m0r3_h34r78347}` |
| [Saint Mary's Circuit](reverse-engineering/saint-marys-circuit/) | 150 | `BYPASS_CTF{7h3_pul53_r3fu53d_70_d13}` |
| [Tweaked](reverse-engineering/tweaked/) | 200 | `BYPASS_CTF{tw34k3d_sb0x_n0t_4es_tr4c3_m3_1f_u_c4n}` |

### Miscellaneous

| Challenge | Points | Flag |
|---|---:|---|
| [The Reservoir Crossing](miscellaneous/the-reservoir-crossing/) | 100 | `BYPASS_CTF{c4rry_7h3_w319h7_70937h3r}` |
| [Silver Lake Supply Run](miscellaneous/silver-lake-supply-run/) | 150 | `BYPASS_CTF{0n3_m0r3_m1l3_83f0r3_d4wn}` |
| [Winter Protocol](miscellaneous/winter-protocol/) | 200 | `BYPASS_CTF{winter_protocol_ab5a310c75cfd31b3c68c296e79018fb}` |
| [Cordyceps Census](miscellaneous/cordyceps-census/) | 200 | `BYPASS_CTF{cordyceps_census_d2cb6be32e9057854b43abc5ade69799}` |
| [Butter+Flyyy](miscellaneous/butter-flyyy/) | 150 | `BYPASS_CTF{YOu_GOt_FlaG}` |
| [Dead Air II](miscellaneous/dead-air-ii/) | 250 | `BYPASS_CTF{l00k_f0r_th3_l1ght_9585a3be8211f2f6b279474331ee765f035392fc4ca721c9}` |
| [Firefly Infected Trials](miscellaneous/firefly-infected-trials/) | 150 | `BYPASS_CTF{7h3_1mp05518l3_m4ch1n3_dr34m3d}` |
| [Residual Signal](miscellaneous/residual-signal/) | 250 | `BYPASS_CTF{DUSK_F4LLS_TW1CE}` |
| [Seraphite Headcount](miscellaneous/seraphite-headcount/) | 100 | `BYPASS_CTF{n0_0n3_15_ju57_4_num83r}` |
| [Free Bonussssss](miscellaneous/free-bonus/) | 100 | (not recorded) |
| [The Hidden Dungeon](miscellaneous/the-hidden-dungeon/) | 200 | `X: 47855, Z: -80546` (coordinates; flag string not recorded) |
| [The Last Retry](miscellaneous/the-last-retry/) | 200 | `BYPASS_CTF{e2621e83763cad62ce2ae36f6c51}` |
| [WLF Roll Call](miscellaneous/wlf-roll-call/) | 150 | `BYPASS_CTF{3v3ry_m1551n9_f4c3_m4773r3d}` |

### Steganography

| Challenge | Points | Flag |
|---|---:|---|
| [The Ladder Tax](steganography/the-ladder-tax/) | 150 | `BYPASS_CTF{gr4v17y_h45_n0_jur15d1c710n}` |
| [Nocturne Relay](steganography/nocturne-relay/) | 250 | `BYPASS_CTF{nocturne_relay_155faf4e66694bf62f8d6094d2c275e6}` |
| [Dead Air Hymn](steganography/dead-air-hymn/) | 200 | `BYPASS_CTF{dead_air_hymn_1d946854842a069aa56e4dec90da72fb}` |
| [The Breath We Lost](steganography/the-breath-we-lost/) | 100 | `BYPASS_CTF{endure_and_survive}` |
| [The Brick Tax](steganography/the-brick-tax/) | 150 | `BYPASS_CTF{0n3_p3bbl3_07h3r_w4y_70_v1c70ry}` |
| [The Last Exposure](steganography/the-last-exposure/) | 100 | `BYPASS_CTF{th3_c4m3r4_n3v3r_bl1nk3d}` |
| [The Colours We Lost](steganography/the-colours-we-lost/) | 150 | `BYPASS_CTF{18.607,73.875}` |
| [The Drawer Ledger](steganography/the-drawer-ledger/) | 150 | `BYPASS_CTF{l457_5p00n_54v3d_c1v1l1z4710n}` |

### Hardware

| Challenge | Points | Flag |
|---|---:|---|
| [Firefly Pager](hardware/firefly-pager/) | 150 | `BYPASS_CTF{F0LLOW_THE_C4LL_GR4PH}` |
| [Dead Air](hardware/dead-air/) | 150 | `BYPASS_CTF{B4UD_R4T3_1S_NOT_G1V3N}` |
| [The Last Witness](hardware/the-last-witness/) | 250 | `BYPASS_CTF{9a549df95f703b1ba88fcc1f1137edc48697ca629dc99dc12a2ce4c726b2729f}` |
| [Feral Circuit](hardware/feral-circuit/) | 200 | `BYPASS_CTF{feral_circuit_73fbfc602356d5cc79253748c5511ec1}` |

### Pwn

| Challenge | Points | Flag |
|---|---:|---|
| [Cuttlefish](pwn/cuttlefish/) | 100 | `BYPASS_CTF{ink_vm_r4w_curs0r_oob_st4ck_r0p_f93cff54}` |
| [Obelisk](pwn/obelisk/) | 100 | `BYPASS_CTF{0b3l1sk_c00k13_typ3_c0nfus10n_4bf63c49}` |
| [Reliquary](pwn/reliquary/) | 150 | `BYPASS_CTF{sl4b_uaf_d3r1v3d_l34ks_orw_345b817a}` |

### Web

| Challenge | Points | Flag |
|---|---:|---|
| [Build Games](web/build-games/) | 100 | `BYPASS_CTF{1d0r_pl4y3r_l0ck3r_1d_sw4p}` |
| [Need to Know](web/need-to-know/) | 250 | `bypass{f1c7d2bb1aa2a930fc7bf031}` |
| [Paper Trail](web/paper-trail/) | 250 | `bypass{f5b39799929fb13f268d5c13}` |

### Sanity

| Challenge | Points | Flag |
|---|---:|---|
| [Sanity Check](sanity/sanity-check/) | 101 | (not recorded) |
