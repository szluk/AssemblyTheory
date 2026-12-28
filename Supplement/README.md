# Assembly theory: identical repeats, different assembly indices

Supplementary data and reproducibility code | Szymon Tworz and Wawrzyniec Bieniawski

## Where to find what

| In the article | Data | Scripts in code/ |
|---|---|---|
| Table 1, Theorems 1 and 2, first collisions | binary.csv, search_log.txt, check_log.txt | binary.py, check.py |
| Table 2 | rank_reversal.csv, bracketings.csv | rank.py |
| Table 3, pairs of length 14 and 15 | extended.csv, trees15.csv, extended_log.txt | extended.py |
| tRNA sources and shuffles | sources.csv, templates.csv, M2b.csv, regeneration_log.txt | regenerate.py |
| Table 4 and the group counts of Section 5 | collisions.csv, panel_checks.csv, named_groups.csv, panel_log.txt, review_checks.txt | panel.py, check_trna_panel.py |
| ASI of the shuffles | asi_bounds.csv, milp_log.txt, milp_sample.csv | milp_check.py, milp_sample.py |
| Table 5, Figures 3 and 4 | rho_summary.csv, rho_by_source.csv, rho_binary_7_12.csv, correlations_log.txt | correlations.py |
| Other statements of Section 6 | correlation_checks.csv, correlation_checks_log.txt | correlation_checks.py |

The conventions of all scores are in code/scores.py and, for LZ78, non-overlapping LZ77 and Re-Pair ties, in code/extended.py. SHA256SUMS lists the checksums of all files except itself and .gitattributes, which keeps Git from changing line endings.

## Panel provenance and checks

All analyses use the stored sequences and zero-based shuffle indices. From the extracted Supplement directory, use Python 3.10+ with assertions enabled.

    python code/regenerate.py
    python code/panel.py
    python code/check_trna_panel.py
    python code/milp_check.py
    python code/milp_sample.py

The first command regenerates every word in data/M2b.csv and checks the order within each source. The second rescans all five forward scores. The third checks the recorded bounds and the alternative groupings, including reverse scores. The last two require NumPy and SciPy with scipy.optimize.milp. milp_check.py solves the three shuffles of Table 4 and two further shuffles of A05. milp_sample.py solves 560 shuffles, 20 drawn at random from each source with a fixed seed, and writes data/milp_sample.csv. All 560 agree with the stored ASI. It takes about half an hour on one core. The other three commands use the standard library. For full numerical recomputation use python code/milp_check.py --all. This can take substantially longer.

### Sequence selection

data/sources.csv contains source IDs, taxa, versioned mitochondrial RefSeq accessions or GtRNAdb representative identifiers and loci, database links, retrieval dates, seeds and the exact templates used. Identifier mapping was recovered from the project acquisition log step1_run.log and the genome directory list in common.py. Sequences were checked against the archived structures.csv and the panel templates. The date 2026-12-18 comes from the acquisition report. The accession for an A record identifies the mitochondrial genome. B identifiers are local to the specified genome directory. A representative locus need not be the only copy. A repeat comparison with NCBI on 27 December 2026 found every A template as a tRNA-Ser feature of its RefSeq record and every B template in a reference genome of its species. The S. cerevisiae gene carries an 18-base intron, which is absent from the template.

A01–A14: extract the strand-oriented Ser(AGY) tRNA feature from the mitochondrial GenBank record returned by NCBI, using the GCU anticodon to distinguish the two serine tRNAs. B01–B14: select Phe-GAA entries in the mature tRNA files from GtRNAdb. Exclude pseudogenes and use high-confidence cytosolic annotations where available. Remove introns and terminal CCA. Select the most common processed sequence, breaking ties by the highest tRNAscan-SE score. B11–B14 share one sequence. The 28 source labels correspond to 25 distinct templates.

### Shuffle method and provenance of ASI values

The shuffles are uniformly random Eulerian walks, the method of Altschul and Erickson (1985, doi:10.1093/oxfordjournals.molbev.a040370) in the form for k-letter words with Wilson's algorithm for the last exits, as in uShuffle (Jiang et al. 2008, doi:10.1186/1471-2105-9-192). The implementation is our own. code/regenerate.py uses the traversal in the archived nullmodels3.py. Dinucleotides are vertices, and every trinucleotide occurrence is a distinct directed edge. Random walks select last exits leading to the terminal vertex. Randomise the other outgoing edges, then traverse from the original leading dinucleotide. Seed Python's random.Random once per source with the first four bytes of SHA-256 of null|SOURCE_ID|M2b interpreted as a little-endian unsigned integer. The generator reproduces 1,000 successive draws per source. No deduplication or sorting is applied within a source.

ASI of every shuffle was computed with the exact solver KRFAST47, gene variant, version exp-krfast47-genes-20261216. It reports a value only when the proven lower bound equals the cost of an explicit pathway. A separate program verified every pathway. data/asi_bounds.csv is the original run table null_M2b.csv. Join (id,k) to (source,k) in M2b.csv. All 28,000 rows have status exact and matching lower and upper bounds. The original executable and per-word proof traces are not included. Equality of stored bounds checks consistency of the run records. It is not an independent proof of optimality. The independent MILP was rerun for A05 indices 303 and 882 and B05 indices 680, 706 and 787. data/milp_log.txt gives the source, index, feasible value and lower bound. The model was then run on the random sample of 560 shuffles described above. The remaining labels are supplied from the original run.

### Reading the results

data/panel_checks.csv lists group counts and ASI ranges. The denominator counts groups of size two or more, each once. The numerator counts groups whose maximum ASI exceeds the minimum. The rows use these keys.

- forward: source, sorted repeat multiplicities at every length and five forward scores.
- pooled_templates: same key with the template sequence replacing the source label.
- both_directions: forward key plus all five reverse scores.
- named: source plus the complete named inventory, including maximum disjoint counts, without scores.
- named_forward: named key plus the five forward scores.

data/named_groups.csv lists all 460 non-singleton groups for the named key. Indices and ASI values appear in matching order. In the named_forward comparison the sole matching pair is A08 indices 369 and 851, both ASI 40. These are synthetic controls.

## Binary evidence

- data/binary.csv gives all 8,190 nonempty A/B words of lengths 1 through 12, their exact ASI, five forward scores, five reversed scores, one dictionary and a final tokenisation. A dictionary contains the nonletter blocks used in a construction. For each block, any split into two earlier entries or letters works.
- code/exact.py enumerates constructible subsets of words with at least two disjoint occurrences. In an optimal derivation tree every subtree with a repeated root label has repeated descendants. Contracting maximal repeated subtrees leaves a segmentation into letters and dictionary words. The remaining binary joins cost the token count minus one. Conversely each such segmentation and dictionary gives a program at the stated cost. Dynamic programming finds the least token count. This proves completeness of the search. A branch is pruned only if its dictionary already costs at least the incumbent.
- code/check.py recomputes all minima, validates the saved constructions, and checks the first collision lengths. It independently enumerates every full binary tree for the four example words. The minimum number of distinct internal labels is the SLP minimum because each label can retain any one of its displayed splits into shorter labels. Expanding a program conversely gives a tree. The check also validates the packet formulas for 1 to 10 slots on both endpoint words.
- data/search_log.txt contains length, number of groups, number with varying ASI and up to two examples. The key is the full named inventory plus all ten scores. data/check_log.txt adds the five-score forward-only search. The length-11 pair AAAABBABBBA and ABBBAAAABBA ties in the forward direction. The main example survives reversal.
- code/scores.py fixes algorithm conventions, adapted from the project modules baselines.py and features3.py with an additional LZW counter. LZ76 uses the Kaspar–Schuster count with a possible final incomplete phrase. LZ77 permits overlap and emits one token per longest previous match or literal. LZW counts output codes, with all letters available initially and no resets or end code. Re-Pair uses disjoint frequencies and earliest first occurrence for ties. Sequitur scans rules in insertion order, digrams from left to right, and restores digram uniqueness and rule utility to a fixed point. Grammar scores charge k−1 per right-hand side of length k including the start rule. These scores are scalar summaries, not bitstreams.

## Table 2 and the rank reversal

    python code/rank.py

This regenerates data/rank_reversal.csv and data/bracketings.csv. The first file contains the four rows of Table 2, the words and example optimal decompositions. The second reports the full distribution of distinct internal labels over 58,786 binary trees per row. Counts are for parenthesisations, not unique assembly programs. The code checks the minimum against both the dictionary search and binary.csv, and tests all ten strict score inequalities. The letters u and v distinguish this pair from x and y in Table 1.

## Table 3 and the extended searches

    python code/extended.py

This regenerates data/extended.csv and data/trees15.csv. The console output is recorded in data/extended_log.txt. The extended CSV gives both directions for all pairs. The column all_RePair_costs lists the possible costs when the choice among tied digrams varies. Each chosen digram is always replaced from left to right. Non-overlapping LZ77 uses the longest match in the completed prefix, with one token for a literal. LZ78 starts with an empty dictionary and counts an unfinished final phrase.

The search tests lengths 2 through 14. Length 1 admits no distinct pair of equal composition. Complementary composition classes are equivalent under a simultaneous exchange of letters. For the extended collision test the key includes the named inventory and seven scores in both directions. For strict rank reversal the five original scores are checked through length 12. The stronger test through length 14 adds non-overlapping LZ77 and requires the strict inequality for all Re-Pair digram choices. LZ78 is reported separately. The algorithm filters by scores before solving candidate pairs. It does not need a table of all exact minima beyond length 12.

For each length-15 example, a set of internal labels is encoded by a bit mask. At every split, the union of the two child masks and the root label receives the product of the child counts. Summing over splits counts every ordered binary tree once. The result is a histogram of 2,674,440 bracketings per word.

## Amplification details

For each slot i take two letters A_i and B_i and two distinct single-use markers L_i and R_i, all private to that slot. Concatenate r packets L_i w_i R_i. A marker cannot enter a repeated word. The dictionary splits by slot. Minimal segmentation and dictionary costs consequently add, with two extra marker tokens per slot and r−1 boundary joins. With j copies of y the resulting ASI is 10r−1+j.

The counters in table order for the four single packets are as follows. In these examples L and R denote the unique markers of one packet.

    L x R       6  9 10 10 10
    L y R       6  9 10 10 10
    R rev(x) L  7  9 10 10 10
    R rev(y) L  7  9 10 10 10

For example the forward LZ76 phrases are L | A | AB | AABB | BAB | BAR and L | A | AB | ABB | BAA | BBAR. The final marker makes the last phrase new. The reversed versions are R | A | B | BA | BBB | AA | BAAL and R | A | B | BA | ABBB | ABA | AL. Earlier slots contain none of these letters. LZW entries added across packet boundaries can never match again. In either grammar heuristic, no rule can span a unique marker. Interleaving Re-Pair substitutions on disjoint alphabets preserves local order. In Sequitur, a completed earlier packet has no pending violation and its rules cannot be reused by later packets. The start rule costs one extra join at each packet boundary. Thus the five totals are 6r, 9r, 10r, 11r−1, 11r−1 forward and 7r, 9r, 10r, 11r−1, 11r−1 backward. This construction allows a growing alphabet. It does not prove an unbounded gap on a fixed binary alphabet.

## tRNA-derived panel

- data/templates.csv contains the 28 source sequences and project identifiers. Group A comprises mitochondrial Ser(AGY), group B cytosolic Phe(GAA). Templates came from the project’s results/pathways JSON files. They are not included among the 28,000 control rows as original observations.
- data/M2b.csv includes all 1,000 trinucleotide-preserving shuffles per template. Each shuffle also preserves its two-letter prefix and suffix. The original panel is from the project snapshot of 19 December 2026. LZW was added by rescoring each stored word. The ASI bounds coincided and status was exact on every row. The original executable is not redistributed.
- code/panel.py recomputes five scores, checks trinucleotide preservation within sources and regenerates the group table. A group fixes source, multiplicity spectrum and the five forward scores including LZW. For each length ≥4 the spectrum lists the multiplicities of repeated words in sorted order. The number of singletons follows from the length. Lengths 1–3 are already fixed by the source controls. Unlike the binary example, the panel groups need not share the names of longer repeats or the disjoint counts. No causal or population interpretation is intended.
- data/collisions.csv lists the 298 groups with differing ASI, including all member indices. The denominator of 498 counts groups with ≥2 members. A total of 27,461 groups were obtained. The three 74-letter examples in Table 4 are source B05_M_jannaschii, k = 680, 706, 787 in order of increasing ASI. The data are synthetic shuffles of the same sequence.
- code/milp_check.py assigns binary activation variables to repeated words. A selected word requires one unit of split flow to shorter active words or letters. A unit flow across sequence positions spells the target from active words and letters. The objective counts activated words plus segmentation flow cost minus one. With fixed activations a shortest path and one valid split per active word suffice, so the flow variables may be continuous. The two numeric columns in data/milp_log.txt give the rounded feasible cost and solver bound.
- data/panel_log.txt records the three group counts from the full panel run.

All biological examples here illustrate finite-string combinatorics. No tests of evolutionary selection, folding, or clinical function are made.

## Table 5, Figures 3 and 4 and the rest of Section 6

    python code/correlations.py
    python code/correlation_checks.py

Table 5 and Figures 3 and 4 use data/M2b.csv and data/binary.csv. The first command regenerates data/rho_summary.csv, data/rho_binary_7_12.csv and data/rho_by_source.csv. It was run with pandas 2.2.3 and NumPy 2.3.5, and pandas 3.0.5 with NumPy 2.5.3 gives identical files. The figures are embedded in the LaTeX source as TikZ coordinates. The folder figures/ holds them as PDF and PNG. Figure 4 uses vertical offsets to separate overlapping points.

The length column uses Pearson correlation on centred within-length midranks. The source column is an equal-weight mean of 28 Spearman coefficients. The null randomly relabels ASI within each source under exchangeability of shuffles, retaining the score vectors. The script uses 10,000 two-sided draws with seed 42, plus-one p-values and fivefold Bonferroni adjustment. The binary enumeration is descriptive. These exploratory analyses concern generated controls, not independent samples of organisms.

The second command writes data/correlation_checks.csv. For each score it gives the mean of the 28 source coefficients for forward and for backward reading, the mean over the 25 distinct templates (the four identical sources counted once), the pooled coefficient for backward reading and the standard deviation in the whole panel and within sources (root mean square). It repeats the permutation test for the backward LZW mean with 200,000 draws and seed 1. It also checks that Re-Pair ranks first and LZW last within every source in both reading directions, and that Re-Pair and Sequitur equal ASI for every binary word up to length six.
