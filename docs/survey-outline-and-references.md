# AI-Assisted Cryptanalysis: Survey Outline and References

Snapshot of the Claude Doc as of 3 December 2026. Edit the doc, not this file: <https://claude.ai/artifact/Jbfgnr4Wh3KanmNM4SguqP>

## Framing: Five Areas, Five Different Answers

AI helps most where the target is already weak or where the attack hits an implementation; against full-strength AES, RSA, SHA-2/3 or ML-KEM it has broken nothing. The talk's thesis is that "AI-assisted cryptanalysis" is really five separate claims, and each needs its own verdict.

| Area | What AI has actually done | What it has not done | Verdict for the talk |
| --- | --- | --- | --- |
| 1. Classical ciphers (Caesar, Vigenère, substitution, Enigma) | Identifies the cipher type from ciphertext alone (80.24% over 56 cipher types); solves short substitution ciphers end to end; learns polyalphabetic decryption functions | Nothing that classical cryptanalysis could not already do: hill climbing with n-gram scores is still a strong baseline | Works well, on ciphers that were already broken. Useful for automation and historical archives |
| 2. Reduced-round and lightweight ciphers (Speck, Simon, PRESENT) | Neural distinguishers beat purely differential ones on round-reduced Speck32/64; neural-aided key recovery reaches up to 14 of 22 rounds | No full-round break; Gohr's key recovery was later beaten in time by a classical attack; scaling to 128-bit ciphers such as AES is open | A genuine new research tool that complements classical cryptanalysis, not a revolution |
| 3. Side-channel attacks on implementations (power and EM traces of AES, Kyber) | CNNs recover secrets from masked and jittered implementations without manual trace alignment, including a fifth-order masked Kyber on a Cortex-M4 | Needs physical access and a profiling device; breaks the implementation, not the mathematics | Where AI matters most in practice today; evaluators now assume deep-learning attackers |
| 4. Full-strength modern primitives (AES, RSA, SHA-2/3, ML-KEM) | Nothing broken. ML attacks on LWE work only on sparse, low-weight secrets; a claimed neural break of full DES and 3DES could not be reproduced | No key recovery, plaintext recovery or collision on any full-strength standard | The hype check: theory says efficiently learning a good cipher would amount to breaking it |
| 5. LLMs as cryptanalysis assistants | Solve many classical and CTF crypto tasks; found real bugs in OpenSSL (12 of 12 CVEs in the January 2026 release); broke two competition candidates through new design flaws | Brittle on unfamiliar inputs; every widely deployed primitive tested at full strength held | Fastest-moving area; the impact is on implementations and weak candidate schemes |

Each row becomes one part of the talk, and every number here is sourced in the reference list below.

## Slide Outline: 20 Slides in Seven Parts

The talk runs 20 slides at about a minute each, with two slides per demo and two for the hype check; references go on backup slides after slide 20. Titles are written as claims so each slide states its point. "Topic N" refers to the numbered lecture topics in the syllabus.

| # | Slide title (the claim) | Content and visual | Key sources | Course link or demo |
| --- | --- | --- | --- | --- |
| 1 | AI-assisted cryptanalysis: what works, what doesn't, and why | Title, name, course, Prof. Ogiela, date | | |
| 2 | Cryptanalysis is learning a hidden function | Rivest's analogy: the attacker learns the key-indexed decryption function from examples, and attack models (ciphertext-only, known- and chosen-plaintext) map onto learning protocols. Kearns and Valiant: efficiently learning some function classes would break RSA | Rivest 1991; Kearns & Valiant 1994 | W1; attack models from topic 1 |
| 3 | Five areas, five different answers | The framing table above as a five-column visual, colour-coded by verdict | All areas | Topics 1, 2, 3, 6, 8 |
| 4 | How to judge an "AI breaks crypto" claim | A five-question checklist reused through the talk: Which cipher, how many rounds? Full key space? Attack model and data? Compared with the best classical attack? Code released and reproduced? | Gerault et al. 2026; Xiao et al. 2019 | |
| 5 | Classical ciphers: ML identifies and solves them | Cipher-type detection (56 types, 80.24%); seq2seq on short substitution ciphers; CipherGAN on shift and Vigenère; an LSTM learning Enigma decryption when given the key | Leierzopf et al. 2021; Aldarrab & May 2021; Gomez et al. 2018; Greydanus 2017 | Topic 1 |
| 6 | Demo 1: telling classical ciphers apart | Notebook results: accuracy against ciphertext length, confusion matrix, ML against a classical Vigenère solver | Focardi & Luccio 2018; Leierzopf et al. 2021 | Demo 1; U1 |
| 7 | Classical cryptanalysis was already enough | Frequency analysis and Kasiski break these; hill climbing and simulated annealing solved the Hagelin M-209 and WWI messages. ML adds automation and robustness to noise and unknown languages, not new capability | Lasry 2018; Kambhatla et al. 2018 | Topic 1 |
| 8 | Speck32/64 and the differential setup | One ARX round as a diagram; 22 rounds; input difference (0x0040, 0x0000); the task is telling real ciphertext pairs from random ones | Gohr 2019 and its code | Topic 2; W1 |
| 9 | Gohr 2019: a ResNet beats the difference table | On 9 rounds, key rank about 5 times lower than a DDT-based distinguisher; the 11-round attack leaves about 38 bits of security; the network uses features no purely differential distinguisher sees | Gohr 2019 | Topic 2 |
| 10 | Demo 2: reproducing Gohr's distinguisher | Notebook results: accuracy by rounds (5, 6, maybe 7) beside Gohr's published values; training curve; CPU time | Gohr 2019 and its code | Demo 2; U1 |
| 11 | After Gohr: more rounds, clear limits | Practical 13-round Speck32/64 and 16-round Simon32/64 attacks; 14 rounds reported later; what the network actually learns; a classical attack later beat Gohr's in time; published neural distinguishers cover only a few of AES's 10 rounds; scaling is open | Bao et al. 2022; Benamira et al. 2021; Bellini et al. 2023; Gerault et al. 2026 | Topic 2 |
| 12 | Side channels: attack the device, not the cipher | Power and EM traces leak key-dependent values; a profiled attack is supervised classification. Visual: trace, model, key byte | Kocher et al. 1999 | Topic 2 (AES implementations); W2 |
| 13 | Deep learning made profiled attacks beat countermeasures | First DL attacks on masked AES (2016); CNNs with data augmentation against jitter (2017); the open ASCAD dataset; small efficient CNNs (2020); metric: key rank | Maghrebi et al. 2016; Cagli et al. 2017; Benadjila et al. 2020; Zaid et al. 2020; Picek et al. 2023 | W2; U1 |
| 14 | Post-quantum implementations are targets too | DL recovers messages from a fifth-order masked Kyber on a Cortex-M4 and from a masked FPGA Kyber-512 (99% shared-key recovery). The mathematics of ML-KEM is untouched; implementations need countermeasures | Dubrova et al. 2023; Ji & Dubrova 2023 and 2025 | Topic 6 (key transfer); W2 |
| 15 | Hype check: no AI attack on full AES, RSA or SHA | Best classical attack on full AES-128 is still 2^126.1 operations; RSA records come from the number field sieve; SHA-1 fell to classical cryptanalysis; black-box DL predicts outputs for about as many rounds as linear and differential attacks reach on small ciphers; Kearns and Valiant explain why | Bogdanov et al. 2011; Boudot et al. 2020; Stevens et al. 2017; Kimura et al. 2022; Kearns & Valiant 1994 | Topics 2, 3, 8; W1 |
| 16 | Anatomy of an over-claim | The slide-4 checklist applied: a neural DES and 3DES break that could not be reproduced; "full-round Speck" only with keys limited to 64 ASCII characters; ML on LWE only for sparse secrets (Kyber parameters, Hamming weight 9 to 11, 28 to 36 hours) | Alani 2012; Xiao et al. 2019; So 2020; Wenger et al. 2022 and 2025; Li et al. 2023 | Topics 2, 6 |
| 17 | LLMs: strong on familiar tasks, brittle off-distribution | GPT-4 decodes a shift cipher 51% of the time when the answer is likely text, 13% when it is not; best CipherBank score under 50 of 100; expert level on recall and routine exploits, weak at multi-step reasoning; agents solve CTF tasks that take humans up to 11 minutes | McCoy et al. 2024; Li et al. 2025; Wang et al. 2025; Zhang et al. 2025 | Topic 1; W1 |
| 18 | LLMs in real security work, 2024 to 2026 | An AI-written fuzz target found OpenSSL CVE-2024-9143; an AI system found all 12 CVEs in OpenSSL's 27 January 2026 release (mostly memory-safety and parsing bugs, one HIGH); frontier models broke 65 to 86% of known-broken schemes and two candidates through new design flaws, while AES, ChaCha and Speck held | Google 2024; OpenSSL 2026; AISLE 2026; Fluri et al. 2026 | Topics 4, 6 (TLS, S/MIME); W2, W3 |
| 19 | What AI can and cannot do, mapped to the course | Summary table of area, syllabus topic and verdict; one line on cognitive cryptography (topic 10) as AI building security rather than breaking it | Syllabus; Ogiela 2019 | W1 to W3, U1 |
| 20 | Conclusions and outlook | Three takeaways: AI breaks implementations and weak or reduced designs, not the standards; side channels are where it matters now; LLM agents are becoming a code-audit and stress-test tool. Questions | | |

## Annotated Reference List

The list holds 48 sources, grouped like the talk. Each was checked against its publisher, ePrint, arXiv or official page on 3 December 2026; Alani 2012 is confirmed through three papers that cite it, and Ogiela 2019 is as listed in the syllabus. Preprints and vendor sources are marked.

### Background: cryptanalysis as learning

| Source | Venue, year | What it shows | Slides |
| --- | --- | --- | --- |
| [Cryptography and machine learning](https://people.csail.mit.edu/rivest/pubs/pubs/Riv91.pdf), R. L. Rivest | ASIACRYPT '91, LNCS 739, pp. 427–439 ([DOI](https://doi.org/10.1007/3-540-57332-1_36)) | Frames cryptanalysis as learning an unknown function from examples and maps attack types onto learning protocols; good cryptography gives hard-to-learn functions | 2 |
| [Cryptographic limitations on learning Boolean formulae and finite automata](https://doi.org/10.1145/174644.174647), M. Kearns, L. Valiant | Journal of the ACM 41(1), 67–95, 1994 | A polynomial-time learner for these classes, even one only slightly better than guessing, would break RSA and factor Blum integers | 2, 15 |
| [A survey on machine learning applied to symmetric cryptanalysis](https://seminariomatematico.polito.it/rendiconti/80-2/Bellini.pdf), E. Bellini, A. Hambitzer, M. Rossi | Rendiconti del Seminario Matematico (Torino) 80(2), 107–122, 2022 | Broad survey of ML in symmetric cryptanalysis; records that Alani's DES and 3DES results could not be reproduced and that no code was released | 11, 16 |

### Area 1: classical ciphers

| Source | Venue, year | What it shows | Slides |
| --- | --- | --- | --- |
| [Learning the Enigma with Recurrent Neural Networks](https://arxiv.org/abs/1708.07576), S. Greydanus | arXiv:1708.07576, 2017 ([code](https://github.com/greydanus/crypto-rnn)) | A 3000-unit LSTM learns the decryption function of Vigenère, Autokey and Enigma when given the key; the author says it is not aimed at cracking Enigma; known-plaintext key recovery for Vigenère and Autokey | 5 |
| [Unsupervised Cipher Cracking Using Discrete GANs](https://arxiv.org/abs/1801.04883), A. N. Gomez, S. Huang, I. Zhang, B. M. Li, M. Osama, Ł. Kaiser | ICLR 2018 | CipherGAN learns the cipher mapping from unpaired plaintext and ciphertext and cracks shift and Vigenère ciphers; needs plenty of ciphertext | 5 |
| [Decipherment of Substitution Ciphers with Neural Language Models](https://aclanthology.org/D18-1102/), N. Kambhatla, A. Mansouri Bigvand, A. Sarkar | EMNLP 2018, pp. 869–874 | Beam search scored by a neural character model beats n-gram methods, for example on the Beale cipher; the network scores candidates while search does the work | 5, 7 |
| [Can Sequence-to-Sequence Models Crack Substitution Ciphers?](https://aclanthology.org/2021.acl-long.561/), N. Aldarrab, J. May | ACL-IJCNLP 2021, pp. 7226–7235 | An end-to-end multilingual, ciphertext-only model solves 1:1 substitution ciphers of 256 characters or fewer, robust to noise and without language identification | 5 |
| [A Massive Machine-Learning Approach for Classical Cipher Type Detection Using Feature Engineering](https://ecp.ep.liu.se/index.php/histocrypt/article/view/164), E. Leierzopf, N. Kopal, B. Esslinger, H. Lampesberger, E. Hermann | HistoCrypt 2021 ([DOI](https://doi.org/10.3384/ecp183164)) | Engineered features and classifiers identify 56 ACA cipher types from ciphertext alone; best model 80.24%; released as the NCID tool | 5, 6 |
| [Of Ciphers and Neurons: Detecting the Type of Ciphers Using Artificial Neural Networks](https://ep.liu.se/ecp/171/011/ecp2020_171_011.pdf), N. Kopal | HistoCrypt 2020, pp. 77–86 | An earlier, simpler network that separates five classical cipher types; a good size model for demo 1 | 6 |
| [Neural Cryptanalysis of Classical Ciphers](https://ceur-ws.org/Vol-2243/paper10.pdf), R. Focardi, F. L. Luccio | ICTCS 2018, CEUR-WS Vol. 2243 | Networks given features that expose a known weakness (letter frequencies) predict the key of Caesar, Vigenère and substitution ciphers; the template for demo 1 | 6 |
| [A Methodology for the Cryptanalysis of Classical Ciphers with Search Metaheuristics](https://www.uni-kassel.de/upress/online/OpenAccess/978-3-7376-0458-1.OpenAccess.pdf), G. Lasry | PhD thesis, University of Kassel (kassel university press), 2018 | Hill climbing and simulated annealing solve hard cipher machines such as the Hagelin M-209 and original WWI messages: the non-neural baseline that ML must beat | 7 |
| [Decipherment as Regression](https://aclanthology.org/2023.findings-eacl.160/), N. Kambhatla, L. Born, A. Sarkar | Findings of EACL 2023 | A Transformer trained on recurrence-encoded ciphertexts cracks several real historical homophonic ciphers | 5 (optional) |

### Area 2: reduced-round and lightweight ciphers

| Source | Venue, year | What it shows | Slides |
| --- | --- | --- | --- |
| [Improving Attacks on Round-Reduced Speck32/64 Using Deep Learning](https://doi.org/10.1007/978-3-030-26951-7_6), A. Gohr | CRYPTO 2019, LNCS 11693, pp. 150–179 ([ePrint 2019/037](https://eprint.iacr.org/2019/037), [code](https://github.com/agohr/deep_speck)) | ResNet distinguishers beat the full difference distribution table: 9-round key rank about 5 times lower, and 11-round security cut to about 38 bits. The code has pre-trained 5- to 8-round networks and a 5-round training script | 8–10 |
| [A Deeper Look at Machine Learning-Based Cryptanalysis](https://eprint.iacr.org/2021/287), A. Benamira, D. Gérault, T. Peyrin, Q. Q. Tan | EUROCRYPT 2021, LNCS 12696, pp. 805–835 | Explains what Gohr's network uses: differential information including the penultimate and antepenultimate rounds; once those features are found, simpler models do about as well | 11 |
| [Enhancing Differential-Neural Cryptanalysis](https://eprint.iacr.org/2021/719), Z. Bao, J. Guo, M. Liu, L. Ma, Y. Tu | ASIACRYPT 2022, LNCS 13791, pp. 318–347 | Generalised neutral bits give an improved 12-round and the first practical 13-round key recovery on Speck32/64, and a practical 16-round attack on Simon32/64 | 11 |
| [An Assessment of Differential-Neural Distinguishers](https://eprint.iacr.org/2022/1521), A. Gohr, G. Leander, P. Neumann | IACR ePrint 2022/1521 | A critical assessment of neural distinguishers; shows results depend strongly on hyperparameters, which weakens some published comparisons | 4, 11 |
| [A Cipher-Agnostic Neural Training Pipeline with Automated Finding of Good Input Differences](https://doi.org/10.46586/tosc.v2023.i3.184-212), E. Bellini, D. Gérault, A. Hambitzer, M. Rossi | IACR ToSC 2023(3), 184–212 | DBitNet plus an evolutionary search for input differences is competitive with specialised work on Speck32 and Simon32 and extends to XTEA, LEA, HIGHT, PRESENT and others | 11 |
| [Output Prediction Attacks on Block Ciphers using Deep Learning](https://eprint.iacr.org/2021/401), H. Kimura, K. Emura, T. Isobe, R. Ito, K. Ogawa, T. Ohigashi | ACNS 2022 workshops (AIoTS) | Black-box deep learning predicts outputs for about as many rounds as linear and differential attacks reach on small PRESENT-, AES- and TWINE-like ciphers | 15 |
| [Survey: Six Years of Neural Differential Cryptanalysis](https://cic.iacr.org/p/3/2/21), D. Gerault, A. Hambitzer, M. Huppert, S. Picek | IACR Communications in Cryptology 3(2), 2026 ([DOI](https://doi.org/10.62056/a69qxruc2), [ePrint 2024/1300](https://eprint.iacr.org/2024/1300)) | Taxonomy of 238 papers citing Gohr, 71 reviewed in depth; best results (Speck32/64 key recovery up to 14 rounds; its AES entries cover only 2 rounds); notes a classical attack later beat Gohr's in time; calls for standard benchmarks | 4, 11 |

### Area 3: side-channel attacks on implementations

| Source | Venue, year | What it shows | Slides |
| --- | --- | --- | --- |
| [Differential Power Analysis](https://doi.org/10.1007/3-540-48405-1_25), P. Kocher, J. Jaffe, B. Jun | CRYPTO '99, LNCS 1666, pp. 388–397 | Power consumption leaks the secrets a device processes; the founding paper of power analysis | 12 |
| [Breaking Cryptographic Implementations Using Deep Learning Techniques](https://eprint.iacr.org/2016/921), H. Maghrebi, T. Portigliatti, E. Prouff | SPACE 2016, LNCS 10076, pp. 3–26 | The first deep-learning profiled attacks, outperforming template attacks on unprotected and masked AES | 13 |
| [Convolutional Neural Networks with Data Augmentation Against Jitter-Based Countermeasures](https://doi.org/10.1007/978-3-319-66787-4_3), E. Cagli, C. Canovas-Dumas, E. Prouff | CHES 2017, LNCS 10529, pp. 45–68 | CNNs with data augmentation attack misaligned traces end to end, with no realignment or point-of-interest selection | 13 |
| [Deep learning for side-channel analysis and introduction to ASCAD database](https://doi.org/10.1007/s13389-019-00220-8), R. Benadjila, E. Prouff, R. Strullu, E. Cagli, C. Dumas | Journal of Cryptographic Engineering 10, 163–188, 2020 ([ePrint 2018/053](https://eprint.iacr.org/2018/053), [data and code](https://github.com/ANSSI-FR/ASCAD)) | Introduces ASCAD, the first open benchmark of EM traces from a masked AES on an ATmega8515, and studies CNN and MLP choices; the dataset for the optional side-channel demo | 13 |
| [Methodology for Efficient CNN Architectures in Profiling Attacks](https://doi.org/10.13154/tches.v2020.i1.1-36), G. Zaid, L. Bossuet, A. Habrard, A. Venelli | IACR TCHES 2020(1), 1–36 | Small, explainable CNNs beat earlier models on public datasets while being up to 31,810 times less complex | 13 |
| [SoK: Deep Learning-based Physical Side-channel Analysis](https://doi.org/10.1145/3569577), S. Picek, G. Perin, L. Mariot, L. Wu, L. Batina | ACM Computing Surveys 55(11), Art. 227, 2023 | The standard survey of the field: threat model, metrics, datasets and countermeasures | 13 |
| [Breaking a Fifth-Order Masked Implementation of CRYSTALS-Kyber by Copy-Paste](https://doi.org/10.1145/3591866.3593072), E. Dubrova, K. Ngo, J. Gärtner, R. Wang | ACM APKC 2023, pp. 10–20 | "Recursive learning" recovers messages from masked Kyber on an ARM Cortex-M4 up to fifth order | 14 |
| [A Side-Channel Attack on a Masked Hardware Implementation of CRYSTALS-Kyber](https://doi.org/10.1145/3605769.3623992), Y. Ji, E. Dubrova | ASHES 2023, pp. 27–37; extended in [J. Cryptographic Engineering 15, 2025](https://doi.org/10.1007/s13389-025-00375-7) | First attack on a protected hardware Kyber (first-order masked FPGA Kyber-512): deep-learning power analysis recovers the shared key with 99% success over repeated decapsulations | 14 |

### Area 4: full-strength modern primitives and the hype check

| Source | Venue, year | What it shows | Slides |
| --- | --- | --- | --- |
| [Biclique Cryptanalysis of the Full AES](https://eprint.iacr.org/2011/449), A. Bogdanov, D. Khovratovich, C. Rechberger | ASIACRYPT 2011, LNCS 7073, pp. 344–371 | The best classical key recovery on full AES-128 costs 2^126.1, which the authors say does not threaten AES in practice; the bar any AI claim must clear | 15 |
| [The First Collision for Full SHA-1](https://doi.org/10.1007/978-3-319-63688-7_19), M. Stevens, E. Bursztein, P. Karpman, A. Albertini, Y. Markov | CRYPTO 2017, LNCS 10401 | The landmark hash break came from classical cryptanalysis and large-scale computation, not ML | 15 |
| [Comparing the difficulty of factorization and discrete logarithm: a 240-digit experiment](https://eprint.iacr.org/2020/697), F. Boudot, P. Gaudry, A. Guillevic, N. Heninger, E. Thomé, P. Zimmermann | CRYPTO 2020 ([RSA-250 announcement](https://caramba.loria.fr/rsa250.txt)) | RSA factoring records (RSA-240, then RSA-250 in 2020) were set with the number field sieve | 15 |
| [Review of the Advanced Encryption Standard](https://nvlpubs.nist.gov/nistpubs/ir/2021/NIST.IR.8319.pdf), NIST | NISTIR 8319, 2021 | NIST's official review of AES and its known attacks; background reading for slide 15 | 15 |
| Neuro-Cryptanalysis of DES and Triple-DES, M. M. Alani | ICONIP 2012, LNCS, pp. 637–646 | Claimed plaintext recovery for full DES and 3DES from about 2^11 and 2^12 known pairs, with no code released; the cautionary example | 16 |
| [Neural Cryptanalysis: Metrics, Methodology, and Applications in CPS Ciphers](https://arxiv.org/abs/1911.04020), Y. Xiao, Q. Hao, D. D. Yao | IEEE DSC 2019 | Could not reproduce Alani's DES and 3DES results and argues the networks were too small to model full DES | 4, 16 |
| [Deep Learning-Based Cryptanalysis of Lightweight Block Ciphers](https://doi.org/10.1155/2020/3701067), J. So | Security and Communication Networks 2020 | Recovers "full-round" Simon32/64 and Speck32/64 keys only when keys are limited to 64 ASCII characters; a lesson in reading headlines | 16 |
| [SALSA: Attacking Lattice Cryptography with Transformers](https://proceedings.neurips.cc/paper_files/paper/2022/file/e28b3369186459f57c94a9ec9137fac9-Paper-Conference.pdf), E. Wenger, M. Chen, F. Charton, K. Lauter | NeurIPS 2022 | Transformers trained on modular arithmetic recover sparse binary LWE secrets in small to mid dimensions; the authors say more scaling is needed before real systems are affected | 16 |
| [SalsaPicante: A Machine Learning Attack on LWE with Binary Secrets](https://doi.org/10.1145/3576915.3623076), C. Y. Li, J. Sotáková, E. Wenger, M. Malhou, E. Garcelon, F. Charton, K. Lauter | ACM CCS 2023 ([ePrint 2023/340](https://eprint.iacr.org/2023/340)) | Scales the ML attack to dimension 350 and Hamming weight up to 60, from only 4n eavesdropped samples | 16 |
| [Benchmarking Attacks on Learning with Errors](https://eprint.iacr.org/2024/1229), E. Wenger, E. Saxena, M. Malhou, E. Thieu, K. Lauter | IEEE S&P 2025, pp. 279–297 | On Kyber parameters with sparse secrets of Hamming weight 9 to 11, ML attacks recover the secret in 28 to 36 hours. The benchmark deliberately uses sparse secrets, unlike standard ML-KEM, so it is not an attack on deployed ML-KEM | 16 |

### Area 5: LLMs as cryptanalysis assistants

| Source | Venue, year | What it shows | Slides |
| --- | --- | --- | --- |
| [Embers of autoregression show how large language models are shaped by the problem they are trained to solve](https://doi.org/10.1073/pnas.2322420121), R. T. McCoy, S. Yao, D. Friedman, M. D. Hardy, T. L. Griffiths | PNAS 121(41), 2024 ([shift-cipher data](https://rtmccoy.com/embers_shift_ciphers.html)) | GPT-4 decodes a shift cipher 51% of the time when the output is likely text and 13% when it is not; the shifts common online (13, 3, 1) are easier | 17 |
| [CipherBank: Exploring the Boundary of LLM Reasoning Capabilities through Cryptography Challenges](https://aclanthology.org/2025.findings-acl.309/), Y. Li, Q. Pei, M. Sun, H. Lin, C. Ming, X. Gao, J. Wu, C. He, L. Wu | Findings of ACL 2025, pp. 5929–5965 | 2,358 decryption problems over 9 classical and custom algorithms; the best models score under 50 of 100 (Claude 3.5 about 45, o1 about 41) | 17 |
| [AICrypto: Evaluating Cryptography Capabilities of Large Language Models](https://arxiv.org/abs/2507.09580), Y. Wang et al. | arXiv:2507.09580, 2025, revised May 2026 (preprint) | 135 multiple-choice questions, 150 CTF challenges and 30 proofs; 17 LLMs match or beat experts on recall, common exploits and routine proofs, but struggle with abstract maths and multi-step reasoning | 17 |
| [Cybench: A Framework for Evaluating Cybersecurity Capabilities and Risks of Language Models](https://proceedings.iclr.cc/paper_files/paper/2025/hash/3e9412a9c1d93810ef3ef7825115016b-Abstract-Conference.html), A. K. Zhang et al. | ICLR 2025 | 40 professional CTF tasks including crypto; unaided agents solved tasks that took human teams up to 11 minutes, while the hardest took 24 h 54 min | 17 |
| [NYU CTF Bench: A Scalable Open-Source Benchmark Dataset for Evaluating LLMs in Offensive Security](https://arxiv.org/abs/2406.05590), M. Shao et al. | NeurIPS 2024 Datasets and Benchmarks | 200 CSAW CTF challenges with a crypto category (RSA oracle attacks, XOR and ECB tasks) | 17 (optional) |
| [CryptanalysisBench: Can LLMs do Cryptanalysis?](https://arxiv.org/abs/2607.18538), L. Fluri, A. Shafran, N. Carlini, M. Jagielski, M. Nasr, O. Dunkelman, E. Ronen, F. Tramèr | arXiv:2607.18538, July 2026 (preprint) | 191 tasks from NIST competitions; five frontier models break 65 to 86% of schemes with known breaks. 14 schemes fell at full strength, only two (SpoC, KINDI) through genuine design flaws, the rest through specification or reference-code bugs; AES, ChaCha, Speck and the rest of the challenge set held | 18 |
| [Leveling Up Fuzzing: Finding more vulnerabilities with AI](https://security.googleblog.com/2024/11/), O. Chang, D. Liu, J. Metzman (Google) | Google Online Security Blog, 20 Nov 2024 ([tool](https://github.com/google/oss-fuzz-gen)) | AI-generated fuzz targets found 26 vulnerabilities, including OpenSSL CVE-2024-9143, likely present for two decades | 18 |
| [OpenSSL vulnerabilities](https://openssl-library.org/news/vulnerabilities) and [advisory of 27 Jan 2026](https://openssl-library.org/news/secadv/20260127.txt), OpenSSL Project | Official, 2026 | 12 CVEs fixed on 27 January 2026, including HIGH-severity CVE-2025-15467 (a stack overflow in CMS parsing reachable before any authentication), which OpenSSL credits to Aisle Research | 18 |
| [AISLE Discovered 12 out of 12 OpenSSL Vulnerabilities](https://aisle.com/blog/aisle-discovered-12-out-of-12-openssl-vulnerabilities), AISLE Research | Vendor blog, January 2026 ([press release with the OpenSSL CTO's quote](https://aisle.com/newsroom/press-releases/aisle-finds-12-vulnerabilities-in-openssl)) | The vendor's account of how its AI system found the 12 bugs in CMS, PKCS#12, QUIC and other code; counts are the vendor's, cross-checked against OpenSSL's credits | 18 |

### Course context

| Source | Venue, year | What it shows | Slides |
| --- | --- | --- | --- |
| Course syllabus, Cryptography and Security, AGH 2026/27 | Project file | Lecture topics 1 to 10 and learning outcomes W1 to W3, U1 to U3 used for the course links | 3, 19 |
| Cognitive Solutions for Security and Cryptography, M. R. Ogiela | Cognitive Systems Research 55, 258–261, 2019 (listed in the syllabus) | The lecturer's own framing of cognitive approaches in cryptography; read it before writing slide 19's closing line | 19 |

## Demo Hooks: What the Notebook must Produce

The notebook (step 2) needs five exhibits for slides 6 and 10, all runnable on a CPU or free Colab with fixed seeds, pinned dependencies and figures saved as files. Anything beyond these is optional.

### Demo 1, classical ciphers (slide 6)

- Data: public-domain English text, letters only; random keys for Caesar, Vigenère (key length 3 to 10), monoalphabetic substitution and columnar transposition; ciphertext lengths 50, 100, 200 and 500.
- Model: a cipher-type classifier on engineered features (index of coincidence, letter-frequency profile, bigram statistics), following Focardi & Luccio and NCID; a small character CNN as a variant if time allows.
- Exhibit 1: accuracy against ciphertext length, one line per model.
- Exhibit 2: confusion matrix at 100 characters.
- Exhibit 3: a small table comparing an ML key predictor with a classical chi-squared solver on Vigenère keys, to test slide 7's claim that classical methods are already enough.

### Demo 2, Gohr's Speck32/64 distinguisher (slide 10)

- Cipher: Speck32/64 in vectorised NumPy, checked against the published test vector (Gohr's speck.py includes the check).
- Data: plaintext pairs with input difference (0x0040, 0x0000), labelled real or random as in Gohr's code.
- Model: Gohr's residual network in its small one-block form, as in the repository's pre-trained nets, for 5 and 6 rounds, and 7 if time allows; PyTorch or Keras both work.
- Baseline: a simple model (logistic regression or a small MLP) on ciphertext differences only, to show what the ResNet adds.
- Exhibit 4: validation accuracy by rounds, ours beside Gohr's published values, with sample counts and training time.
- Exhibit 5: the training curve for one round count.
- Framing for the slide: this reproduces a distinguisher, not the 11-round key recovery.

### Optional: side-channel demo on ASCAD

Only if time is left after demos 1 and 2: load the ASCAD fixed-key traces, train a small Zaid-style CNN and plot key rank against the number of attack traces. Check the download size first.

## Open Questions and Caveats

Four things need your input before the slides are final; the rest are caveats to keep in mind when presenting.

- [x] Ask Prof. Ogiela for the presentation date and length; the plan assumes about 20 minutes for 20 slides.
- [x] Ask whether a references slide is enough or a written reference list is expected.
- [x] Confirm the demo scope: classical ciphers plus Gohr (recommended, CPU-friendly) or swap one for ASCAD.
- [ ] Check the lecture slides on cognitive cryptography before writing slide 19's closing line.

Caveats: CryptanalysisBench and AICrypto are preprints, not peer reviewed. The AISLE counts are a vendor's claims, cross-checked against OpenSSL's own credits. The classical attack that beat Gohr's in time is cited through the 2026 survey only, because its reference entry could not be retrieved.
