# PROJECT DESCRIPTION - VERSION 6.1

## 1. Project scope and framing

This project is a continuation of the sWGS CNA study in the original paper: https://link.springer.com/article/10.1186/s13046-025-03434-3. I will re-run SAMURAI on the CATS sWGS samples and do analyses the original paper did not do. I need to precisely describe how my analysis differs from the original paper.

This is a CNA project using CATS shallow WGS from cfDNA only; it does not use the targeted sequencing of 77 genes. Use "CNA" or "CNA event" instead of "mutation," because readers usually understand "mutation" to mean a sequence change such as an SNV or indel. Forget about VAF in this project: VAF is for small mutations such as SNVs or indels, not CNAs.

This is an exploratory, hypothesis-generating analysis, not necessarily a definitive resistance biomarker discovery study.

this project must de organized in a way to make it all reproducible: sharing all the code, all the finds, etc.

## 2. Pilot and main project

First, perform the whole analysis on a pilot using low computational resources (my personal laptop). The pilot uses only 8 samples: 4 samples from each of 2 patients. It should imitate the main analysis; the only intended difference is that the pilot uses a few samples while the main analysis uses all available samples. Run it to test the code and pipeline, create all or most of the code to adapt for the main analysis, and draw no scientific conclusions from the pilot. The main analysis will follow the pilot and use all available CATS sWGS data. Treat the pilot analysis as the main project while developing the workflow. Store all project files in the pilot repository: https://github.com/vladimirsouza/sclc-cfdna-swgs-cna-pilot-analysis. Read its README for context. The files used to run the SAMURAI analysis are in the repository. The project notes include considerations for the main analysis, and the pilot should do the same analysis only for testing. Tell me honestly if an assumption is right or wrong. you need to always tell me the truth about weather what i'm saying is right or wrong. don't say i'm right only to please me, i want the truth. so be honest always.

The 8 samples have already been downloaded and SAMURAI liquid-biopsy analysis has already been run on them; all SAMURAI output files were created - see the files used to SAMURAI in https://github.com/vladimirsouza/sclc-cfdna-swgs-cna-pilot-analysis. The tree outputs show the generated filenames and paths in the data/ and samurai_output/ folders; those folders are not in the repository. The SAMURAI outputs are inputs to my downstream analysis.

```
(base) vladimir@vladimir-pc:~/Documents/repos/sclc-cfdna-swgs-cna/pilot_analysis$ tree data/
data/
├── fastq
│   ├── SRR33483266.fastq.gz
│   ├── SRR33483267.fastq.gz
│   ├── SRR33483268.fastq.gz
│   ├── SRR33483269.fastq.gz
│   ├── SRR33483285.fastq.gz
│   ├── SRR33483286.fastq.gz
│   ├── SRR33483287.fastq.gz
│   └── SRR33483288.fastq.gz
├── SRR_Acc_List.txt
└── tmp

3 directories, 9 files
(base) vladimir@vladimir-pc:~/Documents/repos/sclc-cfdna-swgs-cna/pilot_analysis$ tree samurai_output/
samurai_output/
├── alignment
│   ├── CATS-008_T0.bam
│   ├── CATS-008_T1.bam
│   ├── CATS-008_T2.bam
│   ├── CATS-008_T3.bam
│   ├── CATS-023_t0.bam
│   ├── CATS-023_t1.bam
│   ├── CATS-023_t2.bam
│   └── CATS-023_t3.bam
├── cinmetrics
│   └── cinmetrics_summary_mqc.tsv
├── cn_plots
│   └── ichorcna
│       └── genome_plot.pdf
├── fastqc
│   ├── CATS-008_T0_fastqc.html
│   ├── CATS-008_T0_fastqc.zip
│   ├── CATS-008_T1_fastqc.html
│   ├── CATS-008_T1_fastqc.zip
│   ├── CATS-008_T2_fastqc.html
│   ├── CATS-008_T2_fastqc.zip
│   ├── CATS-008_T3_fastqc.html
│   ├── CATS-008_T3_fastqc.zip
│   ├── CATS-023_t0_fastqc.html
│   ├── CATS-023_t0_fastqc.zip
│   ├── CATS-023_t1_fastqc.html
│   ├── CATS-023_t1_fastqc.zip
│   ├── CATS-023_t2_fastqc.html
│   ├── CATS-023_t2_fastqc.zip
│   ├── CATS-023_t3_fastqc.html
│   └── CATS-023_t3_fastqc.zip
├── gistic
│   ├── all_lesions.conf_99.txt
│   ├── amp_genes.conf_99.txt
│   ├── amp_qplot.pdf
│   ├── del_genes.conf_99.txt
│   ├── del_qplot.pdf
│   ├── final_results
│   │   ├── maftools_bubble.png
│   │   └── maftools_summary_mqc.png
│   ├── raw_copy_number.pdf
│   └── scores.gistic
├── ichorcna
│   ├── all_segments_ichorcna_gistic.seg
│   ├── all_segments_ichorcna_signatures.seg
│   ├── CATS-008_T0
│   │   ├── CATS-008_T0_bias.pdf
│   │   ├── CATS-008_T0_CNA_chrchr10.pdf
│   │   ├── CATS-008_T0_CNA_chrchr11.pdf
│   │   ├── CATS-008_T0_CNA_chrchr12.pdf
│   │   ├── CATS-008_T0_CNA_chrchr13.pdf
│   │   ├── CATS-008_T0_CNA_chrchr14.pdf
│   │   ├── CATS-008_T0_CNA_chrchr15.pdf
│   │   ├── CATS-008_T0_CNA_chrchr16.pdf
│   │   ├── CATS-008_T0_CNA_chrchr17.pdf
│   │   ├── CATS-008_T0_CNA_chrchr18.pdf
│   │   ├── CATS-008_T0_CNA_chrchr19.pdf
│   │   ├── CATS-008_T0_CNA_chrchr1.pdf
│   │   ├── CATS-008_T0_CNA_chrchr20.pdf
│   │   ├── CATS-008_T0_CNA_chrchr21.pdf
│   │   ├── CATS-008_T0_CNA_chrchr22.pdf
│   │   ├── CATS-008_T0_CNA_chrchr2.pdf
│   │   ├── CATS-008_T0_CNA_chrchr3.pdf
│   │   ├── CATS-008_T0_CNA_chrchr4.pdf
│   │   ├── CATS-008_T0_CNA_chrchr5.pdf
│   │   ├── CATS-008_T0_CNA_chrchr6.pdf
│   │   ├── CATS-008_T0_CNA_chrchr7.pdf
│   │   ├── CATS-008_T0_CNA_chrchr8.pdf
│   │   ├── CATS-008_T0_CNA_chrchr9.pdf
│   │   ├── CATS-008_T0_correction_chrchr10.pdf
│   │   ├── CATS-008_T0_correction_chrchr11.pdf
│   │   ├── CATS-008_T0_correction_chrchr12.pdf
│   │   ├── CATS-008_T0_correction_chrchr13.pdf
│   │   ├── CATS-008_T0_correction_chrchr14.pdf
│   │   ├── CATS-008_T0_correction_chrchr15.pdf
│   │   ├── CATS-008_T0_correction_chrchr16.pdf
│   │   ├── CATS-008_T0_correction_chrchr17.pdf
│   │   ├── CATS-008_T0_correction_chrchr18.pdf
│   │   ├── CATS-008_T0_correction_chrchr19.pdf
│   │   ├── CATS-008_T0_correction_chrchr1.pdf
│   │   ├── CATS-008_T0_correction_chrchr20.pdf
│   │   ├── CATS-008_T0_correction_chrchr21.pdf
│   │   ├── CATS-008_T0_correction_chrchr22.pdf
│   │   ├── CATS-008_T0_correction_chrchr2.pdf
│   │   ├── CATS-008_T0_correction_chrchr3.pdf
│   │   ├── CATS-008_T0_correction_chrchr4.pdf
│   │   ├── CATS-008_T0_correction_chrchr5.pdf
│   │   ├── CATS-008_T0_correction_chrchr6.pdf
│   │   ├── CATS-008_T0_correction_chrchr7.pdf
│   │   ├── CATS-008_T0_correction_chrchr8.pdf
│   │   ├── CATS-008_T0_correction_chrchr9.pdf
│   │   ├── CATS-008_T0_genomeWide_all_sols.pdf
│   │   ├── CATS-008_T0_genomeWideCorrection.pdf
│   │   ├── CATS-008_T0_genomeWide_n0.5-p2.pdf
│   │   ├── CATS-008_T0_genomeWide_n0.5-p3.pdf
│   │   ├── CATS-008_T0_genomeWide_n0.5-p4.pdf
│   │   ├── CATS-008_T0_genomeWide_n0.5-p5.pdf
│   │   ├── CATS-008_T0_genomeWide_n0.6-p2.pdf
│   │   ├── CATS-008_T0_genomeWide_n0.6-p3.pdf
│   │   ├── CATS-008_T0_genomeWide_n0.6-p4.pdf
│   │   ├── CATS-008_T0_genomeWide_n0.6-p5.pdf
│   │   ├── CATS-008_T0_genomeWide_n0.7-p2.pdf
│   │   ├── CATS-008_T0_genomeWide_n0.7-p3.pdf
│   │   ├── CATS-008_T0_genomeWide_n0.7-p4.pdf
│   │   ├── CATS-008_T0_genomeWide_n0.7-p5.pdf
│   │   ├── CATS-008_T0_genomeWide_n0.8-p2.pdf
│   │   ├── CATS-008_T0_genomeWide_n0.8-p3.pdf
│   │   ├── CATS-008_T0_genomeWide_n0.8-p4.pdf
│   │   ├── CATS-008_T0_genomeWide_n0.8-p5.pdf
│   │   ├── CATS-008_T0_genomeWide_n0.95-p2.pdf
│   │   ├── CATS-008_T0_genomeWide_n0.99-p2.pdf
│   │   ├── CATS-008_T0_genomeWide_n0.99-p3.pdf
│   │   ├── CATS-008_T0_genomeWide_n0.99-p4.pdf
│   │   ├── CATS-008_T0_genomeWide_n0.99-p5.pdf
│   │   ├── CATS-008_T0_genomeWide_n0.9-p2.pdf
│   │   ├── CATS-008_T0_genomeWide_n0.9-p3.pdf
│   │   ├── CATS-008_T0_genomeWide_n0.9-p4.pdf
│   │   ├── CATS-008_T0_genomeWide_n0.9-p5.pdf
│   │   ├── CATS-008_T0_genomeWide.pdf
│   │   └── CATS-008_T0_tpdf.pdf
│   ├── CATS-008_T0.cna.seg
│   ├── CATS-008_T0.correctedDepth.txt
│   ├── CATS-008_T0.params.txt
│   ├── CATS-008_T0.RData
│   ├── CATS-008_T0.seg
│   ├── CATS-008_T0.seg.txt
│   ├── CATS-008_T1
│   │   ├── CATS-008_T1_bias.pdf
│   │   ├── CATS-008_T1_CNA_chrchr10.pdf
│   │   ├── CATS-008_T1_CNA_chrchr11.pdf
│   │   ├── CATS-008_T1_CNA_chrchr12.pdf
│   │   ├── CATS-008_T1_CNA_chrchr13.pdf
│   │   ├── CATS-008_T1_CNA_chrchr14.pdf
│   │   ├── CATS-008_T1_CNA_chrchr15.pdf
│   │   ├── CATS-008_T1_CNA_chrchr16.pdf
│   │   ├── CATS-008_T1_CNA_chrchr17.pdf
│   │   ├── CATS-008_T1_CNA_chrchr18.pdf
│   │   ├── CATS-008_T1_CNA_chrchr19.pdf
│   │   ├── CATS-008_T1_CNA_chrchr1.pdf
│   │   ├── CATS-008_T1_CNA_chrchr20.pdf
│   │   ├── CATS-008_T1_CNA_chrchr21.pdf
│   │   ├── CATS-008_T1_CNA_chrchr22.pdf
│   │   ├── CATS-008_T1_CNA_chrchr2.pdf
│   │   ├── CATS-008_T1_CNA_chrchr3.pdf
│   │   ├── CATS-008_T1_CNA_chrchr4.pdf
│   │   ├── CATS-008_T1_CNA_chrchr5.pdf
│   │   ├── CATS-008_T1_CNA_chrchr6.pdf
│   │   ├── CATS-008_T1_CNA_chrchr7.pdf
│   │   ├── CATS-008_T1_CNA_chrchr8.pdf
│   │   ├── CATS-008_T1_CNA_chrchr9.pdf
│   │   ├── CATS-008_T1_correction_chrchr10.pdf
│   │   ├── CATS-008_T1_correction_chrchr11.pdf
│   │   ├── CATS-008_T1_correction_chrchr12.pdf
│   │   ├── CATS-008_T1_correction_chrchr13.pdf
│   │   ├── CATS-008_T1_correction_chrchr14.pdf
│   │   ├── CATS-008_T1_correction_chrchr15.pdf
│   │   ├── CATS-008_T1_correction_chrchr16.pdf
│   │   ├── CATS-008_T1_correction_chrchr17.pdf
│   │   ├── CATS-008_T1_correction_chrchr18.pdf
│   │   ├── CATS-008_T1_correction_chrchr19.pdf
│   │   ├── CATS-008_T1_correction_chrchr1.pdf
│   │   ├── CATS-008_T1_correction_chrchr20.pdf
│   │   ├── CATS-008_T1_correction_chrchr21.pdf
│   │   ├── CATS-008_T1_correction_chrchr22.pdf
│   │   ├── CATS-008_T1_correction_chrchr2.pdf
│   │   ├── CATS-008_T1_correction_chrchr3.pdf
│   │   ├── CATS-008_T1_correction_chrchr4.pdf
│   │   ├── CATS-008_T1_correction_chrchr5.pdf
│   │   ├── CATS-008_T1_correction_chrchr6.pdf
│   │   ├── CATS-008_T1_correction_chrchr7.pdf
│   │   ├── CATS-008_T1_correction_chrchr8.pdf
│   │   ├── CATS-008_T1_correction_chrchr9.pdf
│   │   ├── CATS-008_T1_genomeWide_all_sols.pdf
│   │   ├── CATS-008_T1_genomeWideCorrection.pdf
│   │   ├── CATS-008_T1_genomeWide_n0.5-p2.pdf
│   │   ├── CATS-008_T1_genomeWide_n0.5-p3.pdf
│   │   ├── CATS-008_T1_genomeWide_n0.5-p4.pdf
│   │   ├── CATS-008_T1_genomeWide_n0.5-p5.pdf
│   │   ├── CATS-008_T1_genomeWide_n0.6-p2.pdf
│   │   ├── CATS-008_T1_genomeWide_n0.6-p3.pdf
│   │   ├── CATS-008_T1_genomeWide_n0.6-p4.pdf
│   │   ├── CATS-008_T1_genomeWide_n0.6-p5.pdf
│   │   ├── CATS-008_T1_genomeWide_n0.7-p2.pdf
│   │   ├── CATS-008_T1_genomeWide_n0.7-p3.pdf
│   │   ├── CATS-008_T1_genomeWide_n0.7-p4.pdf
│   │   ├── CATS-008_T1_genomeWide_n0.7-p5.pdf
│   │   ├── CATS-008_T1_genomeWide_n0.8-p2.pdf
│   │   ├── CATS-008_T1_genomeWide_n0.8-p3.pdf
│   │   ├── CATS-008_T1_genomeWide_n0.8-p4.pdf
│   │   ├── CATS-008_T1_genomeWide_n0.8-p5.pdf
│   │   ├── CATS-008_T1_genomeWide_n0.95-p2.pdf
│   │   ├── CATS-008_T1_genomeWide_n0.99-p2.pdf
│   │   ├── CATS-008_T1_genomeWide_n0.99-p3.pdf
│   │   ├── CATS-008_T1_genomeWide_n0.99-p4.pdf
│   │   ├── CATS-008_T1_genomeWide_n0.99-p5.pdf
│   │   ├── CATS-008_T1_genomeWide_n0.9-p2.pdf
│   │   ├── CATS-008_T1_genomeWide_n0.9-p3.pdf
│   │   ├── CATS-008_T1_genomeWide_n0.9-p4.pdf
│   │   ├── CATS-008_T1_genomeWide_n0.9-p5.pdf
│   │   ├── CATS-008_T1_genomeWide.pdf
│   │   └── CATS-008_T1_tpdf.pdf
│   ├── CATS-008_T1.cna.seg
│   ├── CATS-008_T1.correctedDepth.txt
│   ├── CATS-008_T1.params.txt
│   ├── CATS-008_T1.RData
│   ├── CATS-008_T1.seg
│   ├── CATS-008_T1.seg.txt
│   ├── CATS-008_T2
│   │   ├── CATS-008_T2_bias.pdf
│   │   ├── CATS-008_T2_CNA_chrchr10.pdf
│   │   ├── CATS-008_T2_CNA_chrchr11.pdf
│   │   ├── CATS-008_T2_CNA_chrchr12.pdf
│   │   ├── CATS-008_T2_CNA_chrchr13.pdf
│   │   ├── CATS-008_T2_CNA_chrchr14.pdf
│   │   ├── CATS-008_T2_CNA_chrchr15.pdf
│   │   ├── CATS-008_T2_CNA_chrchr16.pdf
│   │   ├── CATS-008_T2_CNA_chrchr17.pdf
│   │   ├── CATS-008_T2_CNA_chrchr18.pdf
│   │   ├── CATS-008_T2_CNA_chrchr19.pdf
│   │   ├── CATS-008_T2_CNA_chrchr1.pdf
│   │   ├── CATS-008_T2_CNA_chrchr20.pdf
│   │   ├── CATS-008_T2_CNA_chrchr21.pdf
│   │   ├── CATS-008_T2_CNA_chrchr22.pdf
│   │   ├── CATS-008_T2_CNA_chrchr2.pdf
│   │   ├── CATS-008_T2_CNA_chrchr3.pdf
│   │   ├── CATS-008_T2_CNA_chrchr4.pdf
│   │   ├── CATS-008_T2_CNA_chrchr5.pdf
│   │   ├── CATS-008_T2_CNA_chrchr6.pdf
│   │   ├── CATS-008_T2_CNA_chrchr7.pdf
│   │   ├── CATS-008_T2_CNA_chrchr8.pdf
│   │   ├── CATS-008_T2_CNA_chrchr9.pdf
│   │   ├── CATS-008_T2_correction_chrchr10.pdf
│   │   ├── CATS-008_T2_correction_chrchr11.pdf
│   │   ├── CATS-008_T2_correction_chrchr12.pdf
│   │   ├── CATS-008_T2_correction_chrchr13.pdf
│   │   ├── CATS-008_T2_correction_chrchr14.pdf
│   │   ├── CATS-008_T2_correction_chrchr15.pdf
│   │   ├── CATS-008_T2_correction_chrchr16.pdf
│   │   ├── CATS-008_T2_correction_chrchr17.pdf
│   │   ├── CATS-008_T2_correction_chrchr18.pdf
│   │   ├── CATS-008_T2_correction_chrchr19.pdf
│   │   ├── CATS-008_T2_correction_chrchr1.pdf
│   │   ├── CATS-008_T2_correction_chrchr20.pdf
│   │   ├── CATS-008_T2_correction_chrchr21.pdf
│   │   ├── CATS-008_T2_correction_chrchr22.pdf
│   │   ├── CATS-008_T2_correction_chrchr2.pdf
│   │   ├── CATS-008_T2_correction_chrchr3.pdf
│   │   ├── CATS-008_T2_correction_chrchr4.pdf
│   │   ├── CATS-008_T2_correction_chrchr5.pdf
│   │   ├── CATS-008_T2_correction_chrchr6.pdf
│   │   ├── CATS-008_T2_correction_chrchr7.pdf
│   │   ├── CATS-008_T2_correction_chrchr8.pdf
│   │   ├── CATS-008_T2_correction_chrchr9.pdf
│   │   ├── CATS-008_T2_genomeWide_all_sols.pdf
│   │   ├── CATS-008_T2_genomeWideCorrection.pdf
│   │   ├── CATS-008_T2_genomeWide_n0.5-p2.pdf
│   │   ├── CATS-008_T2_genomeWide_n0.5-p3.pdf
│   │   ├── CATS-008_T2_genomeWide_n0.5-p4.pdf
│   │   ├── CATS-008_T2_genomeWide_n0.5-p5.pdf
│   │   ├── CATS-008_T2_genomeWide_n0.6-p2.pdf
│   │   ├── CATS-008_T2_genomeWide_n0.6-p3.pdf
│   │   ├── CATS-008_T2_genomeWide_n0.6-p4.pdf
│   │   ├── CATS-008_T2_genomeWide_n0.6-p5.pdf
│   │   ├── CATS-008_T2_genomeWide_n0.7-p2.pdf
│   │   ├── CATS-008_T2_genomeWide_n0.7-p3.pdf
│   │   ├── CATS-008_T2_genomeWide_n0.7-p4.pdf
│   │   ├── CATS-008_T2_genomeWide_n0.7-p5.pdf
│   │   ├── CATS-008_T2_genomeWide_n0.8-p2.pdf
│   │   ├── CATS-008_T2_genomeWide_n0.8-p3.pdf
│   │   ├── CATS-008_T2_genomeWide_n0.8-p4.pdf
│   │   ├── CATS-008_T2_genomeWide_n0.8-p5.pdf
│   │   ├── CATS-008_T2_genomeWide_n0.95-p2.pdf
│   │   ├── CATS-008_T2_genomeWide_n0.99-p2.pdf
│   │   ├── CATS-008_T2_genomeWide_n0.99-p3.pdf
│   │   ├── CATS-008_T2_genomeWide_n0.99-p4.pdf
│   │   ├── CATS-008_T2_genomeWide_n0.99-p5.pdf
│   │   ├── CATS-008_T2_genomeWide_n0.9-p2.pdf
│   │   ├── CATS-008_T2_genomeWide_n0.9-p3.pdf
│   │   ├── CATS-008_T2_genomeWide_n0.9-p4.pdf
│   │   ├── CATS-008_T2_genomeWide_n0.9-p5.pdf
│   │   ├── CATS-008_T2_genomeWide.pdf
│   │   └── CATS-008_T2_tpdf.pdf
│   ├── CATS-008_T2.cna.seg
│   ├── CATS-008_T2.correctedDepth.txt
│   ├── CATS-008_T2.params.txt
│   ├── CATS-008_T2.RData
│   ├── CATS-008_T2.seg
│   ├── CATS-008_T2.seg.txt
│   ├── CATS-008_T3
│   │   ├── CATS-008_T3_bias.pdf
│   │   ├── CATS-008_T3_CNA_chrchr10.pdf
│   │   ├── CATS-008_T3_CNA_chrchr11.pdf
│   │   ├── CATS-008_T3_CNA_chrchr12.pdf
│   │   ├── CATS-008_T3_CNA_chrchr13.pdf
│   │   ├── CATS-008_T3_CNA_chrchr14.pdf
│   │   ├── CATS-008_T3_CNA_chrchr15.pdf
│   │   ├── CATS-008_T3_CNA_chrchr16.pdf
│   │   ├── CATS-008_T3_CNA_chrchr17.pdf
│   │   ├── CATS-008_T3_CNA_chrchr18.pdf
│   │   ├── CATS-008_T3_CNA_chrchr19.pdf
│   │   ├── CATS-008_T3_CNA_chrchr1.pdf
│   │   ├── CATS-008_T3_CNA_chrchr20.pdf
│   │   ├── CATS-008_T3_CNA_chrchr21.pdf
│   │   ├── CATS-008_T3_CNA_chrchr22.pdf
│   │   ├── CATS-008_T3_CNA_chrchr2.pdf
│   │   ├── CATS-008_T3_CNA_chrchr3.pdf
│   │   ├── CATS-008_T3_CNA_chrchr4.pdf
│   │   ├── CATS-008_T3_CNA_chrchr5.pdf
│   │   ├── CATS-008_T3_CNA_chrchr6.pdf
│   │   ├── CATS-008_T3_CNA_chrchr7.pdf
│   │   ├── CATS-008_T3_CNA_chrchr8.pdf
│   │   ├── CATS-008_T3_CNA_chrchr9.pdf
│   │   ├── CATS-008_T3_correction_chrchr10.pdf
│   │   ├── CATS-008_T3_correction_chrchr11.pdf
│   │   ├── CATS-008_T3_correction_chrchr12.pdf
│   │   ├── CATS-008_T3_correction_chrchr13.pdf
│   │   ├── CATS-008_T3_correction_chrchr14.pdf
│   │   ├── CATS-008_T3_correction_chrchr15.pdf
│   │   ├── CATS-008_T3_correction_chrchr16.pdf
│   │   ├── CATS-008_T3_correction_chrchr17.pdf
│   │   ├── CATS-008_T3_correction_chrchr18.pdf
│   │   ├── CATS-008_T3_correction_chrchr19.pdf
│   │   ├── CATS-008_T3_correction_chrchr1.pdf
│   │   ├── CATS-008_T3_correction_chrchr20.pdf
│   │   ├── CATS-008_T3_correction_chrchr21.pdf
│   │   ├── CATS-008_T3_correction_chrchr22.pdf
│   │   ├── CATS-008_T3_correction_chrchr2.pdf
│   │   ├── CATS-008_T3_correction_chrchr3.pdf
│   │   ├── CATS-008_T3_correction_chrchr4.pdf
│   │   ├── CATS-008_T3_correction_chrchr5.pdf
│   │   ├── CATS-008_T3_correction_chrchr6.pdf
│   │   ├── CATS-008_T3_correction_chrchr7.pdf
│   │   ├── CATS-008_T3_correction_chrchr8.pdf
│   │   ├── CATS-008_T3_correction_chrchr9.pdf
│   │   ├── CATS-008_T3_genomeWide_all_sols.pdf
│   │   ├── CATS-008_T3_genomeWideCorrection.pdf
│   │   ├── CATS-008_T3_genomeWide_n0.5-p2.pdf
│   │   ├── CATS-008_T3_genomeWide_n0.5-p3.pdf
│   │   ├── CATS-008_T3_genomeWide_n0.5-p4.pdf
│   │   ├── CATS-008_T3_genomeWide_n0.5-p5.pdf
│   │   ├── CATS-008_T3_genomeWide_n0.6-p2.pdf
│   │   ├── CATS-008_T3_genomeWide_n0.6-p3.pdf
│   │   ├── CATS-008_T3_genomeWide_n0.6-p4.pdf
│   │   ├── CATS-008_T3_genomeWide_n0.6-p5.pdf
│   │   ├── CATS-008_T3_genomeWide_n0.7-p2.pdf
│   │   ├── CATS-008_T3_genomeWide_n0.7-p3.pdf
│   │   ├── CATS-008_T3_genomeWide_n0.7-p4.pdf
│   │   ├── CATS-008_T3_genomeWide_n0.7-p5.pdf
│   │   ├── CATS-008_T3_genomeWide_n0.8-p2.pdf
│   │   ├── CATS-008_T3_genomeWide_n0.8-p3.pdf
│   │   ├── CATS-008_T3_genomeWide_n0.8-p4.pdf
│   │   ├── CATS-008_T3_genomeWide_n0.8-p5.pdf
│   │   ├── CATS-008_T3_genomeWide_n0.95-p2.pdf
│   │   ├── CATS-008_T3_genomeWide_n0.99-p2.pdf
│   │   ├── CATS-008_T3_genomeWide_n0.99-p3.pdf
│   │   ├── CATS-008_T3_genomeWide_n0.99-p4.pdf
│   │   ├── CATS-008_T3_genomeWide_n0.99-p5.pdf
│   │   ├── CATS-008_T3_genomeWide_n0.9-p2.pdf
│   │   ├── CATS-008_T3_genomeWide_n0.9-p3.pdf
│   │   ├── CATS-008_T3_genomeWide_n0.9-p4.pdf
│   │   ├── CATS-008_T3_genomeWide_n0.9-p5.pdf
│   │   ├── CATS-008_T3_genomeWide.pdf
│   │   └── CATS-008_T3_tpdf.pdf
│   ├── CATS-008_T3.cna.seg
│   ├── CATS-008_T3.correctedDepth.txt
│   ├── CATS-008_T3.params.txt
│   ├── CATS-008_T3.RData
│   ├── CATS-008_T3.seg
│   ├── CATS-008_T3.seg.txt
│   ├── CATS-023_t0
│   │   ├── CATS-023_t0_bias.pdf
│   │   ├── CATS-023_t0_CNA_chrchr10.pdf
│   │   ├── CATS-023_t0_CNA_chrchr11.pdf
│   │   ├── CATS-023_t0_CNA_chrchr12.pdf
│   │   ├── CATS-023_t0_CNA_chrchr13.pdf
│   │   ├── CATS-023_t0_CNA_chrchr14.pdf
│   │   ├── CATS-023_t0_CNA_chrchr15.pdf
│   │   ├── CATS-023_t0_CNA_chrchr16.pdf
│   │   ├── CATS-023_t0_CNA_chrchr17.pdf
│   │   ├── CATS-023_t0_CNA_chrchr18.pdf
│   │   ├── CATS-023_t0_CNA_chrchr19.pdf
│   │   ├── CATS-023_t0_CNA_chrchr1.pdf
│   │   ├── CATS-023_t0_CNA_chrchr20.pdf
│   │   ├── CATS-023_t0_CNA_chrchr21.pdf
│   │   ├── CATS-023_t0_CNA_chrchr22.pdf
│   │   ├── CATS-023_t0_CNA_chrchr2.pdf
│   │   ├── CATS-023_t0_CNA_chrchr3.pdf
│   │   ├── CATS-023_t0_CNA_chrchr4.pdf
│   │   ├── CATS-023_t0_CNA_chrchr5.pdf
│   │   ├── CATS-023_t0_CNA_chrchr6.pdf
│   │   ├── CATS-023_t0_CNA_chrchr7.pdf
│   │   ├── CATS-023_t0_CNA_chrchr8.pdf
│   │   ├── CATS-023_t0_CNA_chrchr9.pdf
│   │   ├── CATS-023_t0_correction_chrchr10.pdf
│   │   ├── CATS-023_t0_correction_chrchr11.pdf
│   │   ├── CATS-023_t0_correction_chrchr12.pdf
│   │   ├── CATS-023_t0_correction_chrchr13.pdf
│   │   ├── CATS-023_t0_correction_chrchr14.pdf
│   │   ├── CATS-023_t0_correction_chrchr15.pdf
│   │   ├── CATS-023_t0_correction_chrchr16.pdf
│   │   ├── CATS-023_t0_correction_chrchr17.pdf
│   │   ├── CATS-023_t0_correction_chrchr18.pdf
│   │   ├── CATS-023_t0_correction_chrchr19.pdf
│   │   ├── CATS-023_t0_correction_chrchr1.pdf
│   │   ├── CATS-023_t0_correction_chrchr20.pdf
│   │   ├── CATS-023_t0_correction_chrchr21.pdf
│   │   ├── CATS-023_t0_correction_chrchr22.pdf
│   │   ├── CATS-023_t0_correction_chrchr2.pdf
│   │   ├── CATS-023_t0_correction_chrchr3.pdf
│   │   ├── CATS-023_t0_correction_chrchr4.pdf
│   │   ├── CATS-023_t0_correction_chrchr5.pdf
│   │   ├── CATS-023_t0_correction_chrchr6.pdf
│   │   ├── CATS-023_t0_correction_chrchr7.pdf
│   │   ├── CATS-023_t0_correction_chrchr8.pdf
│   │   ├── CATS-023_t0_correction_chrchr9.pdf
│   │   ├── CATS-023_t0_genomeWide_all_sols.pdf
│   │   ├── CATS-023_t0_genomeWideCorrection.pdf
│   │   ├── CATS-023_t0_genomeWide_n0.5-p2.pdf
│   │   ├── CATS-023_t0_genomeWide_n0.5-p3.pdf
│   │   ├── CATS-023_t0_genomeWide_n0.5-p4.pdf
│   │   ├── CATS-023_t0_genomeWide_n0.5-p5.pdf
│   │   ├── CATS-023_t0_genomeWide_n0.6-p2.pdf
│   │   ├── CATS-023_t0_genomeWide_n0.6-p3.pdf
│   │   ├── CATS-023_t0_genomeWide_n0.6-p4.pdf
│   │   ├── CATS-023_t0_genomeWide_n0.6-p5.pdf
│   │   ├── CATS-023_t0_genomeWide_n0.7-p2.pdf
│   │   ├── CATS-023_t0_genomeWide_n0.7-p3.pdf
│   │   ├── CATS-023_t0_genomeWide_n0.7-p4.pdf
│   │   ├── CATS-023_t0_genomeWide_n0.7-p5.pdf
│   │   ├── CATS-023_t0_genomeWide_n0.8-p2.pdf
│   │   ├── CATS-023_t0_genomeWide_n0.8-p3.pdf
│   │   ├── CATS-023_t0_genomeWide_n0.8-p4.pdf
│   │   ├── CATS-023_t0_genomeWide_n0.8-p5.pdf
│   │   ├── CATS-023_t0_genomeWide_n0.95-p2.pdf
│   │   ├── CATS-023_t0_genomeWide_n0.99-p2.pdf
│   │   ├── CATS-023_t0_genomeWide_n0.99-p3.pdf
│   │   ├── CATS-023_t0_genomeWide_n0.99-p4.pdf
│   │   ├── CATS-023_t0_genomeWide_n0.99-p5.pdf
│   │   ├── CATS-023_t0_genomeWide_n0.9-p2.pdf
│   │   ├── CATS-023_t0_genomeWide_n0.9-p3.pdf
│   │   ├── CATS-023_t0_genomeWide_n0.9-p4.pdf
│   │   ├── CATS-023_t0_genomeWide_n0.9-p5.pdf
│   │   ├── CATS-023_t0_genomeWide.pdf
│   │   └── CATS-023_t0_tpdf.pdf
│   ├── CATS-023_t0.cna.seg
│   ├── CATS-023_t0.correctedDepth.txt
│   ├── CATS-023_t0.params.txt
│   ├── CATS-023_t0.RData
│   ├── CATS-023_t0.seg
│   ├── CATS-023_t0.seg.txt
│   ├── CATS-023_t1
│   │   ├── CATS-023_t1_bias.pdf
│   │   ├── CATS-023_t1_CNA_chrchr10.pdf
│   │   ├── CATS-023_t1_CNA_chrchr11.pdf
│   │   ├── CATS-023_t1_CNA_chrchr12.pdf
│   │   ├── CATS-023_t1_CNA_chrchr13.pdf
│   │   ├── CATS-023_t1_CNA_chrchr14.pdf
│   │   ├── CATS-023_t1_CNA_chrchr15.pdf
│   │   ├── CATS-023_t1_CNA_chrchr16.pdf
│   │   ├── CATS-023_t1_CNA_chrchr17.pdf
│   │   ├── CATS-023_t1_CNA_chrchr18.pdf
│   │   ├── CATS-023_t1_CNA_chrchr19.pdf
│   │   ├── CATS-023_t1_CNA_chrchr1.pdf
│   │   ├── CATS-023_t1_CNA_chrchr20.pdf
│   │   ├── CATS-023_t1_CNA_chrchr21.pdf
│   │   ├── CATS-023_t1_CNA_chrchr22.pdf
│   │   ├── CATS-023_t1_CNA_chrchr2.pdf
│   │   ├── CATS-023_t1_CNA_chrchr3.pdf
│   │   ├── CATS-023_t1_CNA_chrchr4.pdf
│   │   ├── CATS-023_t1_CNA_chrchr5.pdf
│   │   ├── CATS-023_t1_CNA_chrchr6.pdf
│   │   ├── CATS-023_t1_CNA_chrchr7.pdf
│   │   ├── CATS-023_t1_CNA_chrchr8.pdf
│   │   ├── CATS-023_t1_CNA_chrchr9.pdf
│   │   ├── CATS-023_t1_correction_chrchr10.pdf
│   │   ├── CATS-023_t1_correction_chrchr11.pdf
│   │   ├── CATS-023_t1_correction_chrchr12.pdf
│   │   ├── CATS-023_t1_correction_chrchr13.pdf
│   │   ├── CATS-023_t1_correction_chrchr14.pdf
│   │   ├── CATS-023_t1_correction_chrchr15.pdf
│   │   ├── CATS-023_t1_correction_chrchr16.pdf
│   │   ├── CATS-023_t1_correction_chrchr17.pdf
│   │   ├── CATS-023_t1_correction_chrchr18.pdf
│   │   ├── CATS-023_t1_correction_chrchr19.pdf
│   │   ├── CATS-023_t1_correction_chrchr1.pdf
│   │   ├── CATS-023_t1_correction_chrchr20.pdf
│   │   ├── CATS-023_t1_correction_chrchr21.pdf
│   │   ├── CATS-023_t1_correction_chrchr22.pdf
│   │   ├── CATS-023_t1_correction_chrchr2.pdf
│   │   ├── CATS-023_t1_correction_chrchr3.pdf
│   │   ├── CATS-023_t1_correction_chrchr4.pdf
│   │   ├── CATS-023_t1_correction_chrchr5.pdf
│   │   ├── CATS-023_t1_correction_chrchr6.pdf
│   │   ├── CATS-023_t1_correction_chrchr7.pdf
│   │   ├── CATS-023_t1_correction_chrchr8.pdf
│   │   ├── CATS-023_t1_correction_chrchr9.pdf
│   │   ├── CATS-023_t1_genomeWide_all_sols.pdf
│   │   ├── CATS-023_t1_genomeWideCorrection.pdf
│   │   ├── CATS-023_t1_genomeWide_n0.5-p2.pdf
│   │   ├── CATS-023_t1_genomeWide_n0.5-p3.pdf
│   │   ├── CATS-023_t1_genomeWide_n0.5-p4.pdf
│   │   ├── CATS-023_t1_genomeWide_n0.5-p5.pdf
│   │   ├── CATS-023_t1_genomeWide_n0.6-p2.pdf
│   │   ├── CATS-023_t1_genomeWide_n0.6-p3.pdf
│   │   ├── CATS-023_t1_genomeWide_n0.6-p4.pdf
│   │   ├── CATS-023_t1_genomeWide_n0.6-p5.pdf
│   │   ├── CATS-023_t1_genomeWide_n0.7-p2.pdf
│   │   ├── CATS-023_t1_genomeWide_n0.7-p3.pdf
│   │   ├── CATS-023_t1_genomeWide_n0.7-p4.pdf
│   │   ├── CATS-023_t1_genomeWide_n0.7-p5.pdf
│   │   ├── CATS-023_t1_genomeWide_n0.8-p2.pdf
│   │   ├── CATS-023_t1_genomeWide_n0.8-p3.pdf
│   │   ├── CATS-023_t1_genomeWide_n0.8-p4.pdf
│   │   ├── CATS-023_t1_genomeWide_n0.8-p5.pdf
│   │   ├── CATS-023_t1_genomeWide_n0.95-p2.pdf
│   │   ├── CATS-023_t1_genomeWide_n0.99-p2.pdf
│   │   ├── CATS-023_t1_genomeWide_n0.99-p3.pdf
│   │   ├── CATS-023_t1_genomeWide_n0.99-p4.pdf
│   │   ├── CATS-023_t1_genomeWide_n0.99-p5.pdf
│   │   ├── CATS-023_t1_genomeWide_n0.9-p2.pdf
│   │   ├── CATS-023_t1_genomeWide_n0.9-p3.pdf
│   │   ├── CATS-023_t1_genomeWide_n0.9-p4.pdf
│   │   ├── CATS-023_t1_genomeWide_n0.9-p5.pdf
│   │   ├── CATS-023_t1_genomeWide.pdf
│   │   └── CATS-023_t1_tpdf.pdf
│   ├── CATS-023_t1.cna.seg
│   ├── CATS-023_t1.correctedDepth.txt
│   ├── CATS-023_t1.params.txt
│   ├── CATS-023_t1.RData
│   ├── CATS-023_t1.seg
│   ├── CATS-023_t1.seg.txt
│   ├── CATS-023_t2
│   │   ├── CATS-023_t2_bias.pdf
│   │   ├── CATS-023_t2_CNA_chrchr10.pdf
│   │   ├── CATS-023_t2_CNA_chrchr11.pdf
│   │   ├── CATS-023_t2_CNA_chrchr12.pdf
│   │   ├── CATS-023_t2_CNA_chrchr13.pdf
│   │   ├── CATS-023_t2_CNA_chrchr14.pdf
│   │   ├── CATS-023_t2_CNA_chrchr15.pdf
│   │   ├── CATS-023_t2_CNA_chrchr16.pdf
│   │   ├── CATS-023_t2_CNA_chrchr17.pdf
│   │   ├── CATS-023_t2_CNA_chrchr18.pdf
│   │   ├── CATS-023_t2_CNA_chrchr19.pdf
│   │   ├── CATS-023_t2_CNA_chrchr1.pdf
│   │   ├── CATS-023_t2_CNA_chrchr20.pdf
│   │   ├── CATS-023_t2_CNA_chrchr21.pdf
│   │   ├── CATS-023_t2_CNA_chrchr22.pdf
│   │   ├── CATS-023_t2_CNA_chrchr2.pdf
│   │   ├── CATS-023_t2_CNA_chrchr3.pdf
│   │   ├── CATS-023_t2_CNA_chrchr4.pdf
│   │   ├── CATS-023_t2_CNA_chrchr5.pdf
│   │   ├── CATS-023_t2_CNA_chrchr6.pdf
│   │   ├── CATS-023_t2_CNA_chrchr7.pdf
│   │   ├── CATS-023_t2_CNA_chrchr8.pdf
│   │   ├── CATS-023_t2_CNA_chrchr9.pdf
│   │   ├── CATS-023_t2_correction_chrchr10.pdf
│   │   ├── CATS-023_t2_correction_chrchr11.pdf
│   │   ├── CATS-023_t2_correction_chrchr12.pdf
│   │   ├── CATS-023_t2_correction_chrchr13.pdf
│   │   ├── CATS-023_t2_correction_chrchr14.pdf
│   │   ├── CATS-023_t2_correction_chrchr15.pdf
│   │   ├── CATS-023_t2_correction_chrchr16.pdf
│   │   ├── CATS-023_t2_correction_chrchr17.pdf
│   │   ├── CATS-023_t2_correction_chrchr18.pdf
│   │   ├── CATS-023_t2_correction_chrchr19.pdf
│   │   ├── CATS-023_t2_correction_chrchr1.pdf
│   │   ├── CATS-023_t2_correction_chrchr20.pdf
│   │   ├── CATS-023_t2_correction_chrchr21.pdf
│   │   ├── CATS-023_t2_correction_chrchr22.pdf
│   │   ├── CATS-023_t2_correction_chrchr2.pdf
│   │   ├── CATS-023_t2_correction_chrchr3.pdf
│   │   ├── CATS-023_t2_correction_chrchr4.pdf
│   │   ├── CATS-023_t2_correction_chrchr5.pdf
│   │   ├── CATS-023_t2_correction_chrchr6.pdf
│   │   ├── CATS-023_t2_correction_chrchr7.pdf
│   │   ├── CATS-023_t2_correction_chrchr8.pdf
│   │   ├── CATS-023_t2_correction_chrchr9.pdf
│   │   ├── CATS-023_t2_genomeWide_all_sols.pdf
│   │   ├── CATS-023_t2_genomeWideCorrection.pdf
│   │   ├── CATS-023_t2_genomeWide_n0.5-p2.pdf
│   │   ├── CATS-023_t2_genomeWide_n0.5-p3.pdf
│   │   ├── CATS-023_t2_genomeWide_n0.5-p4.pdf
│   │   ├── CATS-023_t2_genomeWide_n0.5-p5.pdf
│   │   ├── CATS-023_t2_genomeWide_n0.6-p2.pdf
│   │   ├── CATS-023_t2_genomeWide_n0.6-p3.pdf
│   │   ├── CATS-023_t2_genomeWide_n0.6-p4.pdf
│   │   ├── CATS-023_t2_genomeWide_n0.6-p5.pdf
│   │   ├── CATS-023_t2_genomeWide_n0.7-p2.pdf
│   │   ├── CATS-023_t2_genomeWide_n0.7-p3.pdf
│   │   ├── CATS-023_t2_genomeWide_n0.7-p4.pdf
│   │   ├── CATS-023_t2_genomeWide_n0.7-p5.pdf
│   │   ├── CATS-023_t2_genomeWide_n0.8-p2.pdf
│   │   ├── CATS-023_t2_genomeWide_n0.8-p3.pdf
│   │   ├── CATS-023_t2_genomeWide_n0.8-p4.pdf
│   │   ├── CATS-023_t2_genomeWide_n0.8-p5.pdf
│   │   ├── CATS-023_t2_genomeWide_n0.95-p2.pdf
│   │   ├── CATS-023_t2_genomeWide_n0.99-p2.pdf
│   │   ├── CATS-023_t2_genomeWide_n0.99-p3.pdf
│   │   ├── CATS-023_t2_genomeWide_n0.99-p4.pdf
│   │   ├── CATS-023_t2_genomeWide_n0.99-p5.pdf
│   │   ├── CATS-023_t2_genomeWide_n0.9-p2.pdf
│   │   ├── CATS-023_t2_genomeWide_n0.9-p3.pdf
│   │   ├── CATS-023_t2_genomeWide_n0.9-p4.pdf
│   │   ├── CATS-023_t2_genomeWide_n0.9-p5.pdf
│   │   ├── CATS-023_t2_genomeWide.pdf
│   │   └── CATS-023_t2_tpdf.pdf
│   ├── CATS-023_t2.cna.seg
│   ├── CATS-023_t2.correctedDepth.txt
│   ├── CATS-023_t2.params.txt
│   ├── CATS-023_t2.RData
│   ├── CATS-023_t2.seg
│   ├── CATS-023_t2.seg.txt
│   ├── CATS-023_t3
│   │   ├── CATS-023_t3_bias.pdf
│   │   ├── CATS-023_t3_CNA_chrchr10.pdf
│   │   ├── CATS-023_t3_CNA_chrchr11.pdf
│   │   ├── CATS-023_t3_CNA_chrchr12.pdf
│   │   ├── CATS-023_t3_CNA_chrchr13.pdf
│   │   ├── CATS-023_t3_CNA_chrchr14.pdf
│   │   ├── CATS-023_t3_CNA_chrchr15.pdf
│   │   ├── CATS-023_t3_CNA_chrchr16.pdf
│   │   ├── CATS-023_t3_CNA_chrchr17.pdf
│   │   ├── CATS-023_t3_CNA_chrchr18.pdf
│   │   ├── CATS-023_t3_CNA_chrchr19.pdf
│   │   ├── CATS-023_t3_CNA_chrchr1.pdf
│   │   ├── CATS-023_t3_CNA_chrchr20.pdf
│   │   ├── CATS-023_t3_CNA_chrchr21.pdf
│   │   ├── CATS-023_t3_CNA_chrchr22.pdf
│   │   ├── CATS-023_t3_CNA_chrchr2.pdf
│   │   ├── CATS-023_t3_CNA_chrchr3.pdf
│   │   ├── CATS-023_t3_CNA_chrchr4.pdf
│   │   ├── CATS-023_t3_CNA_chrchr5.pdf
│   │   ├── CATS-023_t3_CNA_chrchr6.pdf
│   │   ├── CATS-023_t3_CNA_chrchr7.pdf
│   │   ├── CATS-023_t3_CNA_chrchr8.pdf
│   │   ├── CATS-023_t3_CNA_chrchr9.pdf
│   │   ├── CATS-023_t3_correction_chrchr10.pdf
│   │   ├── CATS-023_t3_correction_chrchr11.pdf
│   │   ├── CATS-023_t3_correction_chrchr12.pdf
│   │   ├── CATS-023_t3_correction_chrchr13.pdf
│   │   ├── CATS-023_t3_correction_chrchr14.pdf
│   │   ├── CATS-023_t3_correction_chrchr15.pdf
│   │   ├── CATS-023_t3_correction_chrchr16.pdf
│   │   ├── CATS-023_t3_correction_chrchr17.pdf
│   │   ├── CATS-023_t3_correction_chrchr18.pdf
│   │   ├── CATS-023_t3_correction_chrchr19.pdf
│   │   ├── CATS-023_t3_correction_chrchr1.pdf
│   │   ├── CATS-023_t3_correction_chrchr20.pdf
│   │   ├── CATS-023_t3_correction_chrchr21.pdf
│   │   ├── CATS-023_t3_correction_chrchr22.pdf
│   │   ├── CATS-023_t3_correction_chrchr2.pdf
│   │   ├── CATS-023_t3_correction_chrchr3.pdf
│   │   ├── CATS-023_t3_correction_chrchr4.pdf
│   │   ├── CATS-023_t3_correction_chrchr5.pdf
│   │   ├── CATS-023_t3_correction_chrchr6.pdf
│   │   ├── CATS-023_t3_correction_chrchr7.pdf
│   │   ├── CATS-023_t3_correction_chrchr8.pdf
│   │   ├── CATS-023_t3_correction_chrchr9.pdf
│   │   ├── CATS-023_t3_genomeWide_all_sols.pdf
│   │   ├── CATS-023_t3_genomeWideCorrection.pdf
│   │   ├── CATS-023_t3_genomeWide_n0.5-p2.pdf
│   │   ├── CATS-023_t3_genomeWide_n0.5-p3.pdf
│   │   ├── CATS-023_t3_genomeWide_n0.5-p4.pdf
│   │   ├── CATS-023_t3_genomeWide_n0.5-p5.pdf
│   │   ├── CATS-023_t3_genomeWide_n0.6-p2.pdf
│   │   ├── CATS-023_t3_genomeWide_n0.6-p3.pdf
│   │   ├── CATS-023_t3_genomeWide_n0.6-p4.pdf
│   │   ├── CATS-023_t3_genomeWide_n0.6-p5.pdf
│   │   ├── CATS-023_t3_genomeWide_n0.7-p2.pdf
│   │   ├── CATS-023_t3_genomeWide_n0.7-p3.pdf
│   │   ├── CATS-023_t3_genomeWide_n0.7-p4.pdf
│   │   ├── CATS-023_t3_genomeWide_n0.7-p5.pdf
│   │   ├── CATS-023_t3_genomeWide_n0.8-p2.pdf
│   │   ├── CATS-023_t3_genomeWide_n0.8-p3.pdf
│   │   ├── CATS-023_t3_genomeWide_n0.8-p4.pdf
│   │   ├── CATS-023_t3_genomeWide_n0.8-p5.pdf
│   │   ├── CATS-023_t3_genomeWide_n0.95-p2.pdf
│   │   ├── CATS-023_t3_genomeWide_n0.99-p2.pdf
│   │   ├── CATS-023_t3_genomeWide_n0.99-p3.pdf
│   │   ├── CATS-023_t3_genomeWide_n0.99-p4.pdf
│   │   ├── CATS-023_t3_genomeWide_n0.99-p5.pdf
│   │   ├── CATS-023_t3_genomeWide_n0.9-p2.pdf
│   │   ├── CATS-023_t3_genomeWide_n0.9-p3.pdf
│   │   ├── CATS-023_t3_genomeWide_n0.9-p4.pdf
│   │   ├── CATS-023_t3_genomeWide_n0.9-p5.pdf
│   │   ├── CATS-023_t3_genomeWide.pdf
│   │   └── CATS-023_t3_tpdf.pdf
│   ├── CATS-023_t3.cna.seg
│   ├── CATS-023_t3.correctedDepth.txt
│   ├── CATS-023_t3.params.txt
│   ├── CATS-023_t3.RData
│   ├── CATS-023_t3.seg
│   ├── CATS-023_t3.seg.txt
│   ├── formatted_segmentation_files
│   │   ├── CATS-008_T0_formatted.seg
│   │   ├── CATS-008_T1_formatted.seg
│   │   ├── CATS-008_T2_formatted.seg
│   │   ├── CATS-008_T3_formatted.seg
│   │   ├── CATS-023_t0_formatted.seg
│   │   ├── CATS-023_t1_formatted.seg
│   │   ├── CATS-023_t2_formatted.seg
│   │   └── CATS-023_t3_formatted.seg
│   ├── ichorcna_summary_mqc.txt
│   ├── ichorCNA_summary.xlsx
│   ├── plot_cnv
│   │   ├── CATS-008_T0.copy_number.png
│   │   ├── CATS-008_T0.copy_number.svg
│   │   ├── CATS-008_T1.copy_number.png
│   │   ├── CATS-008_T1.copy_number.svg
│   │   ├── CATS-008_T2.copy_number.png
│   │   ├── CATS-008_T2.copy_number.svg
│   │   ├── CATS-008_T3.copy_number.png
│   │   ├── CATS-008_T3.copy_number.svg
│   │   ├── CATS-023_t0.copy_number.png
│   │   ├── CATS-023_t0.copy_number.svg
│   │   ├── CATS-023_t1.copy_number.png
│   │   ├── CATS-023_t1.copy_number.svg
│   │   ├── CATS-023_t2.copy_number.png
│   │   ├── CATS-023_t2.copy_number.svg
│   │   ├── CATS-023_t3.copy_number.png
│   │   └── CATS-023_t3.copy_number.svg
│   ├── segments_logR_corrected_gistic.seg
│   └── wigfiles_samples
│       ├── CATS-008_T0.wig
│       ├── CATS-008_T1.wig
│       ├── CATS-008_T2.wig
│       ├── CATS-008_T3.wig
│       ├── CATS-023_t0.wig
│       ├── CATS-023_t1.wig
│       ├── CATS-023_t2.wig
│       └── CATS-023_t3.wig
├── markduplicates
│   ├── CATS-008_T0_markdup.bam
│   ├── CATS-008_T0_markdup.bam.bai
│   ├── CATS-008_T0_markdup.MarkDuplicates.metrics.txt
│   ├── CATS-008_T1_markdup.bam
│   ├── CATS-008_T1_markdup.bam.bai
│   ├── CATS-008_T1_markdup.MarkDuplicates.metrics.txt
│   ├── CATS-008_T2_markdup.bam
│   ├── CATS-008_T2_markdup.bam.bai
│   ├── CATS-008_T2_markdup.MarkDuplicates.metrics.txt
│   ├── CATS-008_T3_markdup.bam
│   ├── CATS-008_T3_markdup.bam.bai
│   ├── CATS-008_T3_markdup.MarkDuplicates.metrics.txt
│   ├── CATS-023_t0_markdup.bam
│   ├── CATS-023_t0_markdup.bam.bai
│   ├── CATS-023_t0_markdup.MarkDuplicates.metrics.txt
│   ├── CATS-023_t1_markdup.bam
│   ├── CATS-023_t1_markdup.bam.bai
│   ├── CATS-023_t1_markdup.MarkDuplicates.metrics.txt
│   ├── CATS-023_t2_markdup.bam
│   ├── CATS-023_t2_markdup.bam.bai
│   ├── CATS-023_t2_markdup.MarkDuplicates.metrics.txt
│   ├── CATS-023_t3_markdup.bam
│   ├── CATS-023_t3_markdup.bam.bai
│   ├── CATS-023_t3_markdup.MarkDuplicates.metrics.txt
│   └── stats
│       ├── CATS-008_T0.flagstat
│       ├── CATS-008_T0.idxstats
│       ├── CATS-008_T0_stats.stats
│       ├── CATS-008_T1.flagstat
│       ├── CATS-008_T1.idxstats
│       ├── CATS-008_T1_stats.stats
│       ├── CATS-008_T2.flagstat
│       ├── CATS-008_T2.idxstats
│       ├── CATS-008_T2_stats.stats
│       ├── CATS-008_T3.flagstat
│       ├── CATS-008_T3.idxstats
│       ├── CATS-008_T3_stats.stats
│       ├── CATS-023_t0.flagstat
│       ├── CATS-023_t0.idxstats
│       ├── CATS-023_t0_stats.stats
│       ├── CATS-023_t1.flagstat
│       ├── CATS-023_t1.idxstats
│       ├── CATS-023_t1_stats.stats
│       ├── CATS-023_t2.flagstat
│       ├── CATS-023_t2.idxstats
│       ├── CATS-023_t2_stats.stats
│       ├── CATS-023_t3.flagstat
│       ├── CATS-023_t3.idxstats
│       └── CATS-023_t3_stats.stats
├── multiqc
│   ├── SAMURAI-Results_multiqc_report_data
│   │   ├── fastqc_adapter_content_plot.txt
│   │   ├── fastqc_per_base_n_content_plot.txt
│   │   ├── fastqc_per_base_sequence_quality_plot.txt
│   │   ├── fastqc_per_sequence_gc_content_plot_Counts.txt
│   │   ├── fastqc_per_sequence_gc_content_plot_Percentages.txt
│   │   ├── fastqc_per_sequence_quality_scores_plot.txt
│   │   ├── fastqc_sequence_counts_plot.txt
│   │   ├── fastqc_sequence_duplication_levels_plot.txt
│   │   ├── fastqc-status-check-heatmap.txt
│   │   ├── fastqc_top_overrepresented_sequences_table.txt
│   │   ├── llms-full.txt
│   │   ├── multiqc_cinmetrics.txt
│   │   ├── multiqc_citations.txt
│   │   ├── multiqc_data.json
│   │   ├── multiqc_fastqc.txt
│   │   ├── multiqc_general_stats.txt
│   │   ├── multiqc_ichorcna.txt
│   │   ├── multiqc.log
│   │   ├── multiqc.parquet
│   │   ├── multiqc_picard_AlignmentSummaryMetrics.txt
│   │   ├── multiqc_picard_baseContent.txt
│   │   ├── multiqc_picard_dups.txt
│   │   ├── multiqc_picard_quality_by_cycle.txt
│   │   ├── multiqc_picard_quality_score_distribution.txt
│   │   ├── multiqc_picard_wgsmetrics.txt
│   │   ├── multiqc_samtools_flagstat.txt
│   │   ├── multiqc_samtools_idxstats.txt
│   │   ├── multiqc_software_versions.txt
│   │   ├── multiqc_sources.txt
│   │   ├── picard_alignment_readlength_plot.txt
│   │   ├── picard_alignment_summary_Aligned_Bases.txt
│   │   ├── picard_alignment_summary_Aligned_Reads.txt
│   │   ├── picard_base_distribution_by_cycle__Adenine.txt
│   │   ├── picard_base_distribution_by_cycle__Cytosine.txt
│   │   ├── picard_base_distribution_by_cycle__Guanine.txt
│   │   ├── picard_base_distribution_by_cycle__Thymine.txt
│   │   ├── picard_base_distribution_by_cycle__Undetermined.txt
│   │   ├── picard_deduplication.txt
│   │   ├── picard_MarkIlluminaAdapters_histogram.txt
│   │   ├── picard_MeanQualityByCycle_histogram_1.txt
│   │   ├── picard_MeanQualityByCycle_histogram.txt
│   │   ├── picard_quality_by_cycle.txt
│   │   ├── picard_QualityScoreDistribution_histogram.txt
│   │   ├── picard_quality_score_distribution.txt
│   │   ├── picard_wgs_metrics_bases.txt
│   │   ├── picard_wgs_metrics_histogram_Counts_Histogram.txt
│   │   ├── picard_wgs_metrics_histogram_Percentage_Drop-Off.txt
│   │   ├── samtools-flagstat-pct-table.txt
│   │   ├── samtools-flagstat-table.txt
│   │   ├── samtools-idxstats-mapped-reads-plot_Normalised_Counts.txt
│   │   ├── samtools-idxstats-mapped-reads-plot_Observed_over_Expected_Counts.txt
│   │   ├── samtools-idxstats-mapped-reads-plot_Raw_Counts.txt
│   │   └── samtools-idxstats-xy-plot.txt
│   ├── SAMURAI-Results_multiqc_report.html
│   └── SAMURAI-Results_multiqc_report_plots
│       ├── pdf
│       │   ├── cinmetrics.pdf
│       │   ├── fastqc_adapter_content_plot.pdf
│       │   ├── fastqc_per_base_n_content_plot.pdf
│       │   ├── fastqc_per_base_sequence_quality_plot.pdf
│       │   ├── fastqc_per_sequence_gc_content_plot_Counts.pdf
│       │   ├── fastqc_per_sequence_gc_content_plot_Percentages.pdf
│       │   ├── fastqc_per_sequence_quality_scores_plot.pdf
│       │   ├── fastqc_sequence_counts_plot-cnt.pdf
│       │   ├── fastqc_sequence_counts_plot-pct.pdf
│       │   ├── fastqc_sequence_duplication_levels_plot.pdf
│       │   ├── fastqc_top_overrepresented_sequences_table.pdf
│       │   ├── ichorcna.pdf
│       │   ├── picard_alignment_readlength_plot.pdf
│       │   ├── picard_alignment_summary_Aligned_Bases-cnt.pdf
│       │   ├── picard_alignment_summary_Aligned_Bases-pct.pdf
│       │   ├── picard_alignment_summary_Aligned_Reads-cnt.pdf
│       │   ├── picard_alignment_summary_Aligned_Reads-pct.pdf
│       │   ├── picard_base_distribution_by_cycle__Adenine.pdf
│       │   ├── picard_base_distribution_by_cycle__Cytosine.pdf
│       │   ├── picard_base_distribution_by_cycle__Guanine.pdf
│       │   ├── picard_base_distribution_by_cycle__Thymine.pdf
│       │   ├── picard_base_distribution_by_cycle__Undetermined.pdf
│       │   ├── picard_deduplication-cnt.pdf
│       │   ├── picard_deduplication-pct.pdf
│       │   ├── picard_quality_by_cycle.pdf
│       │   ├── picard_quality_score_distribution.pdf
│       │   ├── picard_wgs_metrics_bases.pdf
│       │   ├── picard_wgs_metrics_histogram_Counts_Histogram.pdf
│       │   ├── picard_wgs_metrics_histogram_Percentage_Drop-Off.pdf
│       │   ├── samtools-flagstat-pct-table.pdf
│       │   ├── samtools-flagstat-table.pdf
│       │   ├── samtools-idxstats-mapped-reads-plot_Normalised_Counts-cnt.pdf
│       │   ├── samtools-idxstats-mapped-reads-plot_Normalised_Counts-log.pdf
│       │   ├── samtools-idxstats-mapped-reads-plot_Observed_over_Expected_Counts-cnt.pdf
│       │   ├── samtools-idxstats-mapped-reads-plot_Observed_over_Expected_Counts-log.pdf
│       │   ├── samtools-idxstats-mapped-reads-plot_Raw_Counts-cnt.pdf
│       │   ├── samtools-idxstats-mapped-reads-plot_Raw_Counts-log.pdf
│       │   ├── samtools-idxstats-xy-plot-cnt.pdf
│       │   └── samtools-idxstats-xy-plot-pct.pdf
│       ├── png
│       │   ├── cinmetrics.png
│       │   ├── fastqc_adapter_content_plot.png
│       │   ├── fastqc_per_base_n_content_plot.png
│       │   ├── fastqc_per_base_sequence_quality_plot.png
│       │   ├── fastqc_per_sequence_gc_content_plot_Counts.png
│       │   ├── fastqc_per_sequence_gc_content_plot_Percentages.png
│       │   ├── fastqc_per_sequence_quality_scores_plot.png
│       │   ├── fastqc_sequence_counts_plot-cnt.png
│       │   ├── fastqc_sequence_counts_plot-pct.png
│       │   ├── fastqc_sequence_duplication_levels_plot.png
│       │   ├── fastqc_top_overrepresented_sequences_table.png
│       │   ├── ichorcna.png
│       │   ├── picard_alignment_readlength_plot.png
│       │   ├── picard_alignment_summary_Aligned_Bases-cnt.png
│       │   ├── picard_alignment_summary_Aligned_Bases-pct.png
│       │   ├── picard_alignment_summary_Aligned_Reads-cnt.png
│       │   ├── picard_alignment_summary_Aligned_Reads-pct.png
│       │   ├── picard_base_distribution_by_cycle__Adenine.png
│       │   ├── picard_base_distribution_by_cycle__Cytosine.png
│       │   ├── picard_base_distribution_by_cycle__Guanine.png
│       │   ├── picard_base_distribution_by_cycle__Thymine.png
│       │   ├── picard_base_distribution_by_cycle__Undetermined.png
│       │   ├── picard_deduplication-cnt.png
│       │   ├── picard_deduplication-pct.png
│       │   ├── picard_quality_by_cycle.png
│       │   ├── picard_quality_score_distribution.png
│       │   ├── picard_wgs_metrics_bases.png
│       │   ├── picard_wgs_metrics_histogram_Counts_Histogram.png
│       │   ├── picard_wgs_metrics_histogram_Percentage_Drop-Off.png
│       │   ├── samtools-flagstat-pct-table.png
│       │   ├── samtools-flagstat-table.png
│       │   ├── samtools-idxstats-mapped-reads-plot_Normalised_Counts-cnt.png
│       │   ├── samtools-idxstats-mapped-reads-plot_Normalised_Counts-log.png
│       │   ├── samtools-idxstats-mapped-reads-plot_Observed_over_Expected_Counts-cnt.png
│       │   ├── samtools-idxstats-mapped-reads-plot_Observed_over_Expected_Counts-log.png
│       │   ├── samtools-idxstats-mapped-reads-plot_Raw_Counts-cnt.png
│       │   ├── samtools-idxstats-mapped-reads-plot_Raw_Counts-log.png
│       │   ├── samtools-idxstats-xy-plot-cnt.png
│       │   └── samtools-idxstats-xy-plot-pct.png
│       └── svg
│           ├── cinmetrics.svg
│           ├── fastqc_adapter_content_plot.svg
│           ├── fastqc_per_base_n_content_plot.svg
│           ├── fastqc_per_base_sequence_quality_plot.svg
│           ├── fastqc_per_sequence_gc_content_plot_Counts.svg
│           ├── fastqc_per_sequence_gc_content_plot_Percentages.svg
│           ├── fastqc_per_sequence_quality_scores_plot.svg
│           ├── fastqc_sequence_counts_plot-cnt.svg
│           ├── fastqc_sequence_counts_plot-pct.svg
│           ├── fastqc_sequence_duplication_levels_plot.svg
│           ├── fastqc_top_overrepresented_sequences_table.svg
│           ├── ichorcna.svg
│           ├── picard_alignment_readlength_plot.svg
│           ├── picard_alignment_summary_Aligned_Bases-cnt.svg
│           ├── picard_alignment_summary_Aligned_Bases-pct.svg
│           ├── picard_alignment_summary_Aligned_Reads-cnt.svg
│           ├── picard_alignment_summary_Aligned_Reads-pct.svg
│           ├── picard_base_distribution_by_cycle__Adenine.svg
│           ├── picard_base_distribution_by_cycle__Cytosine.svg
│           ├── picard_base_distribution_by_cycle__Guanine.svg
│           ├── picard_base_distribution_by_cycle__Thymine.svg
│           ├── picard_base_distribution_by_cycle__Undetermined.svg
│           ├── picard_deduplication-cnt.svg
│           ├── picard_deduplication-pct.svg
│           ├── picard_quality_by_cycle.svg
│           ├── picard_quality_score_distribution.svg
│           ├── picard_wgs_metrics_bases.svg
│           ├── picard_wgs_metrics_histogram_Counts_Histogram.svg
│           ├── picard_wgs_metrics_histogram_Percentage_Drop-Off.svg
│           ├── samtools-flagstat-pct-table.svg
│           ├── samtools-flagstat-table.svg
│           ├── samtools-idxstats-mapped-reads-plot_Normalised_Counts-cnt.svg
│           ├── samtools-idxstats-mapped-reads-plot_Normalised_Counts-log.svg
│           ├── samtools-idxstats-mapped-reads-plot_Observed_over_Expected_Counts-cnt.svg
│           ├── samtools-idxstats-mapped-reads-plot_Observed_over_Expected_Counts-log.svg
│           ├── samtools-idxstats-mapped-reads-plot_Raw_Counts-cnt.svg
│           ├── samtools-idxstats-mapped-reads-plot_Raw_Counts-log.svg
│           ├── samtools-idxstats-xy-plot-cnt.svg
│           └── samtools-idxstats-xy-plot-pct.svg
├── picard
│   ├── CATS-008_T0.CollectMultipleMetrics.alignment_summary_metrics
│   ├── CATS-008_T0.CollectMultipleMetrics.base_distribution_by_cycle_metrics
│   ├── CATS-008_T0.CollectMultipleMetrics.base_distribution_by_cycle.pdf
│   ├── CATS-008_T0.CollectMultipleMetrics.quality_by_cycle_metrics
│   ├── CATS-008_T0.CollectMultipleMetrics.quality_by_cycle.pdf
│   ├── CATS-008_T0.CollectMultipleMetrics.quality_distribution_metrics
│   ├── CATS-008_T0.CollectMultipleMetrics.quality_distribution.pdf
│   ├── CATS-008_T0.CollectMultipleMetrics.read_length_histogram.pdf
│   ├── CATS-008_T0.CollectWgsMetrics.coverage_metrics
│   ├── CATS-008_T1.CollectMultipleMetrics.alignment_summary_metrics
│   ├── CATS-008_T1.CollectMultipleMetrics.base_distribution_by_cycle_metrics
│   ├── CATS-008_T1.CollectMultipleMetrics.base_distribution_by_cycle.pdf
│   ├── CATS-008_T1.CollectMultipleMetrics.quality_by_cycle_metrics
│   ├── CATS-008_T1.CollectMultipleMetrics.quality_by_cycle.pdf
│   ├── CATS-008_T1.CollectMultipleMetrics.quality_distribution_metrics
│   ├── CATS-008_T1.CollectMultipleMetrics.quality_distribution.pdf
│   ├── CATS-008_T1.CollectMultipleMetrics.read_length_histogram.pdf
│   ├── CATS-008_T1.CollectWgsMetrics.coverage_metrics
│   ├── CATS-008_T2.CollectMultipleMetrics.alignment_summary_metrics
│   ├── CATS-008_T2.CollectMultipleMetrics.base_distribution_by_cycle_metrics
│   ├── CATS-008_T2.CollectMultipleMetrics.base_distribution_by_cycle.pdf
│   ├── CATS-008_T2.CollectMultipleMetrics.quality_by_cycle_metrics
│   ├── CATS-008_T2.CollectMultipleMetrics.quality_by_cycle.pdf
│   ├── CATS-008_T2.CollectMultipleMetrics.quality_distribution_metrics
│   ├── CATS-008_T2.CollectMultipleMetrics.quality_distribution.pdf
│   ├── CATS-008_T2.CollectMultipleMetrics.read_length_histogram.pdf
│   ├── CATS-008_T2.CollectWgsMetrics.coverage_metrics
│   ├── CATS-008_T3.CollectMultipleMetrics.alignment_summary_metrics
│   ├── CATS-008_T3.CollectMultipleMetrics.base_distribution_by_cycle_metrics
│   ├── CATS-008_T3.CollectMultipleMetrics.base_distribution_by_cycle.pdf
│   ├── CATS-008_T3.CollectMultipleMetrics.quality_by_cycle_metrics
│   ├── CATS-008_T3.CollectMultipleMetrics.quality_by_cycle.pdf
│   ├── CATS-008_T3.CollectMultipleMetrics.quality_distribution_metrics
│   ├── CATS-008_T3.CollectMultipleMetrics.quality_distribution.pdf
│   ├── CATS-008_T3.CollectMultipleMetrics.read_length_histogram.pdf
│   ├── CATS-008_T3.CollectWgsMetrics.coverage_metrics
│   ├── CATS-023_t0.CollectMultipleMetrics.alignment_summary_metrics
│   ├── CATS-023_t0.CollectMultipleMetrics.base_distribution_by_cycle_metrics
│   ├── CATS-023_t0.CollectMultipleMetrics.base_distribution_by_cycle.pdf
│   ├── CATS-023_t0.CollectMultipleMetrics.quality_by_cycle_metrics
│   ├── CATS-023_t0.CollectMultipleMetrics.quality_by_cycle.pdf
│   ├── CATS-023_t0.CollectMultipleMetrics.quality_distribution_metrics
│   ├── CATS-023_t0.CollectMultipleMetrics.quality_distribution.pdf
│   ├── CATS-023_t0.CollectMultipleMetrics.read_length_histogram.pdf
│   ├── CATS-023_t0.CollectWgsMetrics.coverage_metrics
│   ├── CATS-023_t1.CollectMultipleMetrics.alignment_summary_metrics
│   ├── CATS-023_t1.CollectMultipleMetrics.base_distribution_by_cycle_metrics
│   ├── CATS-023_t1.CollectMultipleMetrics.base_distribution_by_cycle.pdf
│   ├── CATS-023_t1.CollectMultipleMetrics.quality_by_cycle_metrics
│   ├── CATS-023_t1.CollectMultipleMetrics.quality_by_cycle.pdf
│   ├── CATS-023_t1.CollectMultipleMetrics.quality_distribution_metrics
│   ├── CATS-023_t1.CollectMultipleMetrics.quality_distribution.pdf
│   ├── CATS-023_t1.CollectMultipleMetrics.read_length_histogram.pdf
│   ├── CATS-023_t1.CollectWgsMetrics.coverage_metrics
│   ├── CATS-023_t2.CollectMultipleMetrics.alignment_summary_metrics
│   ├── CATS-023_t2.CollectMultipleMetrics.base_distribution_by_cycle_metrics
│   ├── CATS-023_t2.CollectMultipleMetrics.base_distribution_by_cycle.pdf
│   ├── CATS-023_t2.CollectMultipleMetrics.quality_by_cycle_metrics
│   ├── CATS-023_t2.CollectMultipleMetrics.quality_by_cycle.pdf
│   ├── CATS-023_t2.CollectMultipleMetrics.quality_distribution_metrics
│   ├── CATS-023_t2.CollectMultipleMetrics.quality_distribution.pdf
│   ├── CATS-023_t2.CollectMultipleMetrics.read_length_histogram.pdf
│   ├── CATS-023_t2.CollectWgsMetrics.coverage_metrics
│   ├── CATS-023_t3.CollectMultipleMetrics.alignment_summary_metrics
│   ├── CATS-023_t3.CollectMultipleMetrics.base_distribution_by_cycle_metrics
│   ├── CATS-023_t3.CollectMultipleMetrics.base_distribution_by_cycle.pdf
│   ├── CATS-023_t3.CollectMultipleMetrics.quality_by_cycle_metrics
│   ├── CATS-023_t3.CollectMultipleMetrics.quality_by_cycle.pdf
│   ├── CATS-023_t3.CollectMultipleMetrics.quality_distribution_metrics
│   ├── CATS-023_t3.CollectMultipleMetrics.quality_distribution.pdf
│   ├── CATS-023_t3.CollectMultipleMetrics.read_length_histogram.pdf
│   └── CATS-023_t3.CollectWgsMetrics.coverage_metrics
└── pipeline_info
    ├── execution_trace_2026-10-16_02-41-20.txt
    ├── execution_trace_2026-10-16_11-22-56.txt
    ├── execution_trace_2026-10-16_20-27-49.txt
    ├── execution_trace_2026-10-16_23-22-30.txt
    ├── execution_trace_2026-10-16_23-31-53.txt
    ├── execution_trace_2026-10-21_21-40-48.txt
    ├── execution_trace_2026-10-22_00-54-01.txt
    ├── execution_trace_2026-10-22_00-55-00.txt
    ├── execution_trace_2026-10-23_03-32-27.txt
    ├── execution_trace_2026-10-23_03-35-40.txt
    ├── execution_trace_2026-10-24_00-08-36.txt
    ├── execution_trace_2026-10-25_02-30-04.txt
    ├── execution_trace_2026-10-26_00-33-53.txt
    ├── execution_trace_2026-11-03_11-13-44.txt
    ├── execution_trace_2026-11-03_12-06-51.txt
    ├── execution_trace_2026-11-03_12-16-55.txt
    ├── execution_trace_2026-11-03_12-38-30.txt
    ├── execution_trace_2026-11-03_13-13-32.txt
    ├── execution_trace_2026-11-03_13-30-39.txt
    ├── execution_trace_2026-11-03_13-33-32.txt
    ├── execution_trace_2026-11-04_20-33-16.txt
    ├── execution_trace_2026-11-05_10-03-44.txt
    ├── nf-hrsc_software_mqc_versions.yml
    ├── params_2026-10-16_02-41-25.json
    ├── params_2026-10-16_11-23-00.json
    ├── params_2026-10-16_20-27-57.json
    ├── params_2026-10-16_23-22-35.json
    ├── params_2026-10-16_23-31-58.json
    ├── params_2026-10-21_21-43-07.json
    ├── params_2026-10-22_00-54-06.json
    ├── params_2026-10-22_00-55-05.json
    ├── params_2026-10-23_03-32-35.json
    ├── params_2026-10-23_03-35-48.json
    ├── params_2026-10-24_00-08-41.json
    ├── params_2026-10-25_02-30-09.json
    ├── params_2026-10-26_00-33-58.json
    ├── params_2026-11-03_11-13-50.json
    ├── params_2026-11-03_12-06-55.json
    ├── params_2026-11-03_12-16-59.json
    ├── params_2026-11-03_12-38-35.json
    ├── params_2026-11-03_13-13-36.json
    ├── params_2026-11-03_13-30-44.json
    ├── params_2026-11-03_13-33-37.json
    ├── params_2026-11-04_20-33-24.json
    └── params_2026-11-05_10-03-50.json

30 directories, 1048 files
```

After the pilot, use all samples available in the CATS data. Because the full data are too large, run the main analysis with paid cloud computing; the pilot was run on my personal laptop.

## 3. Candidate scientific questions and project ideas

- Among patients with ES-SCLC treated with first-line atezolizumab plus carboplatin and etoposide, do any CNA regions show a recurrent increase in the magnitude of regional logR deviation from neutral at progression (T3), compared with earlier timepoints, among patients whose ichorCNA-estimated copy-number state remains unchanged and whose sample-level tumor fraction remains relatively stable? If so, could this pattern generate the hypothesis that the relative abundance of tumor cells carrying the CNA increased, while not establishing that this occurred?

- How do genome-wide cfDNA copy-number profiles change from baseline (T0), through early treatment (T1 and T2), to progression (T3) in patients with ES-SCLC treated with first-line atezolizumab plus carboplatin and etoposide?

- How does each patient's T3 CNA architecture compare with T0, and what changes are observed across T1 and T2?

- how SCLC evolves under treatment pressure

- Which CNA regions are first detected at later sampled timepoints, and which show longitudinal changes in estimated copy-number state or regional logR signal during first-line atezolizumab plus carboplatin and etoposide?

- identify CNA regions detected at T0, not detected at T1 or T2, and detected again at T3; and identify CNA regions first detected in the available samples at T3.

- Which CNA regions are first detected in the available samples at progression (T3), or show a stronger regional logR signal at progression than at earlier sampled timepoints, and how do their estimated copy-number states and sample-level tumor fractions compare?

- How does the genomic copy-number architecture of ES-SCLC evolve from treatment-naïve disease to progression during first-line atezolizumab plus carboplatin/etoposide?

- Are recurrently detected CNA regions or longitudinal changes in CNA calls or logR signal associated with observed treatment-response patterns or progression?

- What genomic structure constitutes that tumor signal, and how did that structure change?

- Which CNA regions are detected at T3 but not detected at T0?
- Which CNA regions show an increase in the magnitude of regional logR deviation from neutral between T0 and T3, and how do their estimated copy-number states and sample-level tumor fractions change?
- Are the same CNA regions recurrently detected at T3 across multiple patients, and what do their earlier timepoint calls show?
- Does the T3 genome resemble T0, or has it substantially evolved?
- Among patients who achieved an initial objective response (CR or PR) to first-line atezolizumab, carboplatin, and etoposide and later had disease progression at T3, how did each patient's CNA profile at T3 compare with their baseline (T0) profile, and what changes were observed across the sampled timepoints?
- Are baseline/early CNAs associated with later PFS?
- Are longitudinal CNA signal patterns consistent with the hypothesis that the relative abundance of tumor cells carrying a CNA increased? Consider this interpretation only when regional logR deviation increases while the ichorCNA-estimated copy-number state remains unchanged and sample-level tumor fraction remains relatively stable; the pattern would not establish cellular enrichment. This is hypothesis-generating only.

## 4. Analysis aims, workflow, and outputs

Patient-matched T0 vs T3 CNA comparison

in my paper i will show the exact code that was run, any quality control given from the analysis (including read coverage, among other things), i include COMPUTE_CINMETRICS in the analysis (there is no way to know if they used this in the original paper because of lack of documentation).

Analyze genome-wide CNA evolution with the CATS sWGS data. Compare each patient longitudinally across T0, T1, T2, and T3 whenever available; specific comparisons may focus on selected samples and or timepoints. The full trajectory can show changes a T0-versus-T3 comparison would miss. Track missing samples and incomplete trajectories rather than silently treating them as complete.

Include TF estimates when adequate. Consider TF when comparing CNA profiles, and use TF to interpret CNA detectability, not as a substitute for CNA evidence.

Identify genome-wide copy-number gains and losses.

Across patients, look for recurrently altered genomic regions at progression.

test whether particular baseline CNAs or longitudinal CNA changes are associated with PFS or OS.

Investigate technically credible CNA regions in each patient, including single-patient observations. Recurrence among patients who progressed may support a shared pattern, but is not required and does not establish resistance. Interpret genes overlapping the regions cautiously, considering the resolution of the CNA data. Where clinical data are available, explore associations of baseline or early CNA features with PFS or OS, and of T3 CNAs with post-progression OS. Treat these analyses as hypothesis-generating.

When a CNA is detected at T3 but was not detected at T0, check T1 and T2 to determine when it was first detected.

Provide a Nextflow parameter that lets the user choose which existing comparison tools and/or project scripts to run for longitudinal CNA profile comparisons.

For the main analysis, first run SAMURAI liquid-biopsy analysis on all sWGS samples from the CATS dataset; I ran SAMURAI separately to generate files for downstream analyses. Then run a separate Nextflow pipeline for my downstream longitudinal CNA analysis, using SAMURAI output files as inputs. Before analysis, check that required input files are available and adequate. Validate sample and timepoint metadata.

## 5. CNA interpretation, working hypotheses, and cautions

If the same CNA region, with the same gain-or-loss direction, is reliably detected at T3 in multiple patients, that is a recurrent detection pattern. It may motivate a hypothesis about treatment-associated selection. A gain or amplification may increase the dosage of a growth-promoting gene; a deletion may reduce the dosage of a gene that restrains growth. If cells carrying an alteration reproduce or survive better under treatment, the CNA-bearing population may become more common. Recurrence or increased signal may be consistent with selection, but does not establish cellular selection, a selective advantage, or that the CNA caused resistance. A CNA detected or enriched at progression in multiple patients is a candidate progression-associated finding, not proof of selection.

With these data, I can say that CNA X was first detected at T3 among the available samples, or that its regional logR signal was stronger at T3 than at earlier timepoints. These observations may identify a candidate progression-associated CNA. If the logR signal is stronger while the ichorCNA-estimated copy-number state remains unchanged and the sample-level tumor fraction remains relatively stable, this pattern is consistent with the hypothesis that the relative abundance of tumor cells carrying CNA X increased, but it does not establish that explanation. In patients who initially responded and later progressed, this finding could generate a hypothesis about a CNA potentially relevant to acquired resistance to the first-line regimen. These data cannot pinpoint when CNA X arose. This is because a CNA first detected at T3 may have been present earlier but below the assay's detection limit. Also, no cfDNA from the patient was sequenced between T2 and T3, so the timing of any change within that interval is unknown. In addition, the data cannot establish that CNA X caused progression; any resistance-related interpretation is hypothesis-generating.

As background from the original paper only (not as part of this CNA-only analysis), the authors reported: 1. an APC mutation detected at progression in one patient with an aggressive clinical course and early death; and 2. a relatively high-VAF PTEN mutation in a patient who developed brain metastases.

if same cna repeating in several patients (recurrent CNA), then the full project becomes very promising. however, if almost every patient's T3 CNA profile is essentially a scaled copy of T0, resistance might therefore be driven more by SNVs/indels, subclonal events below detection, epigenetic/transcriptional changes, or mechanisms not captured by shallow-WGS CNA profiling.

meaning of each longitudinal point (need to confirm if this is 100% right): T0 = baseline; T1 = after cycle 1; T2 = after cycle 2; T3 = at disease progression identification.

if T0 shows high TF, but in T1 and T2 TF is low, and in T3 it is high again, those CNAs in T3 don’t necessarily mean they cause the progression. Might be a specific CNA (or group of CNAs) disrupted the capacity of tumor suppression, and any new CNA will not be fought. But the following CNAs after the one that disrupted the tumor suppresion should be randon. But the tumor suppression CNA should appear in a consistent way among the samples that development progression.

if PFS and/or OS are similar between patients that contain and don't contain a specific CNA (or a set of CNAs) in T3, it doesn’t mean that specific CNA is not associated to progression, but we don’t get a strong evidence for that

In the paper they don’t say if the CNAs found in T3 are the same in T0. this could be something new in my paper (among other things; my paper should show more details about how CNA profiles envolved).

among patients that progressed, those that acquire a progression-associated CNA tend to show lower PFS/OS

If a region’s logR signal, calculated from corrected read depth, moves farther from neutral over time while estimated tumor fraction and signals in other CNA regions remain relatively stable, this is consistent with a region-specific change in the observed CNA signal. It could reflect a change in copy-number state, an increase in the fraction of tumor cells carrying the CNA (possibly consistent with expansion of the CNA-bearing tumor population), or both; the signal alone cannot distinguish these explanations. If logR deviations across many CNA regions become more pronounced alongside a rise in estimated tumor fraction, the pattern may partly reflect a higher proportion of tumor-derived cfDNA in plasma (for example, because more tumor cfDNA fragments are shed). A clone carrying CNAs in multiple regions could also become more abundant. For gains and losses, a stronger signal means logR moves farther above or below neutral, respectively.

What can make a CNA uncertain besides low TF (* marks issues ichorCNA models or corrects, but may not fully resolve): sample QC (too few usable reads, poor alignment quality, excessive duplication, uneven coverage); region quality (few usable bins, poor mappability*, repetitive sequence, GC bias*, gaps); read-depth pattern (weak shift, a shift close to the noise level, an isolated bin whose read-depth/logR signal or estimated copy-number state differs from its neighbors*, an inconsistent pattern across neighboring bins*); ichorCNA fit (implausible or ambiguous model, disagreement between segment call and logR); and event detectability (short or subclonal events are harder to detect than broad, strong events at the same TF).

If a single genomic bin has an unusually high or low read-depth/logR signal, while the bins around it do not show a similar shift, that isolated bin might be a outlier and weak evidence for a CNA; it could reflect technical noise or a local sequencing or mapping issue.

ichorCNA guidance notes that samples with estimated TF around 3%-10% may require manual curation to confirm the estimate.

ichorCNA corrects read depth for GC and mappability and uses an HMM to segment neighboring bins and assign copy-number states. It partly handles bin filtering, corrects GC and mappability bias, segmentation using neighboring bins, and estimates of copy-number states, TF, and ploidy. It does not do every QC and interpretation step or provide a complete confidence classification of whether each call is reliable enough for longitudinal comparison. SAMURAI QC tools report sample metrics; manual review may also be appropriate for low-TF or ambiguous fits.

A lower TF does not always mean treatment is working. In this cohort, however, TF clearance by T2 was associated with a more favorable course. Among 27 patients with detectable TF at baseline, the 20 who had TF clearance by T2 had longer PFS than the 7 with incomplete clearance. This supports considering the change in TF from baseline to T2 as an on-treatment indicator that may inform assessment of treatment response, but not as a definitive test of tumor response for every patient. Tumor shedding and the amount of non-tumor cfDNA can also affect TF.

- Segment- or bin-level signal amplitude, such as logR, describes how far the read-depth signal is from the neutral level.
  - logR is a log-scaled measure of corrected read depth relative to the expected level. The sign of one bin's logR does not by itself determine the CNA call, and the signal may vary with TF.
  - logR near 0 indicates read depth close to the expected neutral level.
  - Positive logR indicates more read depth than expected, which can support a gain call.
  - Negative logR indicates less read depth than expected, which can support a loss call.

## 6. Analysis restrictions, PoN, and interpretation

Don’t filter reads by cfDNA fragment size in these sWGS data

Do not use fgbio / UMI-tools for the sWGS

Don't use gnomAD SNVs / ExAC / dbSNP to normalize the reads

Matched-normal DNA is unavailable. I am using SAMURAI’s bundled hg38 500-kb PoN and should document its use and limitations. Apply low-mappability or problematic-region masks consistently; keep PoN, region masking, and CINmetrics transparent.

i could run samurai with IchorCNA’s PoN and without it, so i can compare the results

Keep annotation and pathway analysis proportional to the CNA evidence. First identify robust CNA regions, then annotate genes or cytobands whose genomic coordinates overlap each region. Describe these as genes within or overlapping the CNA, not automatically as genes proven to be functionally affected. With shallow WGS at 500-kb bins, broad events may span many genes, so gene-level and pathway interpretations should be cautious, e.g. don’t say the event (gain, loss) is concentrated in a gene or in a small region around the gene, i have to say that it’s a much larger region and the gene is in this region.

Before interpreting a CNA call or non-detection, assess sample QC and event detectability; a missing call alone does not establish absence. With the CATS data, I can describe whether a CNA was detected or not detected, but cannot always establish when or whether it really arose or whether it truly disappeared. A true CNA may be undetectable when TF is low or the CNA-bearing cell population is a small fraction.

## 7. QC, preprocessing, and CNA-analysis tasks

- Validate sample/timepoint metadata.
- Check for adapters or poor-quality ends; decide on adapter/quality trimming with fastp only if FastQC shows meaningful contamination or poor-quality ends.
- Compare ichorCNA calls with another caller such as WisecondorX as a technical sensitivity check using the same data.
- Harmonize CNA regions across T0, T1, T2, and T3 using a shared genomic representation.
- Classify regions, for example: LOSS, NEUTRAL, GAIN, AMPLIFICATION.

* make a longitudinal CNA-evolution matrix for interpretation of each patient:
Observed pattern classification				T0		T1 and/or T2		T3
Persistent gain detection				Gain		Gain (both)		Gain
Persistent loss detection				Loss		Loss (both)		Loss
Gain first detected at T1/T2 and also detected at T3	Neutral		Gain			Gain
Gain first detected at T3				Neutral		Neutral			Gain
Loss first detected at T1/T2 and also detected at T3	Neutral		Loss			Loss
Loss first detected at T3				Neutral		Neutral			Loss
Detected at T0 and T1/T2, not detected at T3		Gain		Gain			Neutral
No CNA detected at any sampled timepoint		Neutral		Neutral			Neutral
Estimated gain copy-number state increased at T3	Gain		Gain			Amplification
Estimated loss copy-number state decreased at T3	Loss		Loss			Deep loss
Estimated gain copy-number state moved toward neutral	Amplification	Amplification/Gain	Gain
Estimated loss copy-number state moved toward neutral	Deep loss	Deep loss/loss		Loss

* also make a separated classification using logR and tumor fraction:
Observed pattern classification				T0	T1 and T2	T3	LogR					Tumor fraction
Gain logR signal weakened while state stayed the same	Gain	Gain		Gain	LogR deviation moved closer to zero	Relatively stable
Loss logR signal weakened while state stayed the same	Loss	Loss		Loss	LogR deviation moved closer to zero	Relatively stable

- CNA classification based on sample comparison.
- Recurrent-region analysis using GISTIC, running samples from the same timepoint.
- Gene, cytoband, or pathway annotation after CNA calling/recurrent-region analysis.
- Pathway enrichment.
- Longitudinal statistics and visualization.
- WisecondorX comparison of ichorCNA calls.
- CINmetrics analysis.

## 8. Longitudinal CNA profiles comparison approach

Compare the same chromosome coordinates across samples. If all samples use the same reference genome, bin size, and binning settings, their 500-kb bins should have matching coordinates. Segment boundaries should fall on those bin boundaries. Some bins may nevertheless be missing, filtered, or unusable; mark those as unavailable or unassessable, not neutral.

The ichorCNA bin-level .cna.seg file reports estimates for individual bins. Its segment-level .seg file groups consecutive bins with the same inferred state. Thus, if a segment in the segment-level .seg file has a particular state in the copy.number column, the corresponding bins in the bin-level .cna.seg file should have that same state in their copy.number column. This may not always be true for the Corrected_Copy_Number column. If my comparison is segment-based, use the segment-level Corrected_Copy_Number as the segment’s state. Keep the bin-level values for checking and investigating discrepancies. If I instead make a bin-by-bin comparison, use the bin-level values throughout. Compare records by genomic coordinates, not by matching row positions in the .seg or .cna.seg files across timepoints. Compare bin-level rows only after confirming they contain the same bins in the same order. For segment-level files, compare the genomic intervals and their states because segment boundaries may differ.

You can compare bins individually or compare segments directly. With the same grid, the two approaches should give the same state comparison when they use the same state column and usable genomic regions. Segment comparison is more compact because consecutive bins with the same state are grouped; bin comparison also lets you inspect individual values such as logR.

For direct segment comparison, split the chromosome at every segment boundary in all timepoint samples being compared, then compare each sample’s state in each resulting interval. For example, if T0 has a gain from 1-3 Mb and neutral state from 3-5 Mb, while T1 is neutral from 1-2 Mb, gain from 2-4 Mb, and neutral from 4-5 Mb, compare the resulting intervals: 1-2 Mb is gain in T0 and neutral in T1; 2-3 Mb is gain in both; 3-4 Mb is neutral in T0 and gain in T1; 4-5 Mb is neutral in both.

To understand how a CNA changed over time, compare the states across all intervals created by the segment boundaries and report where the segment edges differ. Do not trim segment edges just to make boundaries match.

For segment-based comparison, the segment-level Corrected_Copy_Number is suitable if you use it consistently across samples. It is a post-processing correction for certain calls, not a general improvement to every segment. Many corrected values may equal copy.number, and segment-level and bin-level corrected values may differ. Inspect discrepancies and retain the original copy.number for reference.

Broad regions with the same gain or loss direction across multiple patients are stronger candidates for recurrent CNAs than short regions supported by very few bins. At 500-kb resolution, short events are harder to detect and their boundaries are less certain. But length alone cannot establish that a segment is a CNA or that it is noise: a short shared region could be real, and a long region could be an artifact. Consider direction, signal, sample QC, and recurrence. Expecting broad shared regions to be more common is a hypothesis to examine, not a guaranteed trend. 

For direct comparison, split the chromosome at every segment boundary across all timepoint samples being compared. This creates shared coordinate intervals, including short intervals near segment edges where boundary positions differ. Compare the state in each interval across samples. Short edge intervals may reflect uncertainty in boundary placement or noise, but should not be treated as noise solely because they are short. Assess these intervals separately using their bin-level signal, alongside the TF and QC of the corresponding samples.

## 9. Published approaches and software options

The options below include both executable software and analysis approaches described in published studies. Make them available as comparison workflows only after checking whether they are suitable for the CATS sWGS data. The Davidson and Peneder entries describe published analysis approaches; they are not standalone longitudinal-comparison programs.

- **Davidson et al. (2019): paired copy-number comparison approach**
  - Davidson et al., *Detecting and Tracking Circulating Tumour DNA Copy Number Profiles during First Line Chemotherapy in Oesophagogastric Adenocarcinoma* (2019): https://www.mdpi.com/2072-6694/11/5/736
  - This is a close methodological match because it analyzed low-coverage cfDNA WGS and used ichorCNA with 500-kb bins, although it studied a different cancer and treatment setting.
  - For matched baseline and progression samples, the authors compared absolute copy-number profiles after accounting for tumor content and ploidy. To reduce artifacts caused by differences in tumor content, they made this paired comparison in seven cases with similar tumor fractions above 10% at both timepoints.
  - They measured the fraction of the genome that changed and identified gains and losses.
  - They used `copynumber::interpolate.pcf` to place samples on a common segmentation. This function aligns profiles; the paired change calculation was part of the study's analysis.

- **LiquidCNA: longitudinal subclone-tracking software option**
  - Lakatos et al. (2021), *LiquidCNA: Tracking subclonal evolution from longitudinal liquid biopsies using somatic copy number alterations*: https://www.cell.com/iscience/fulltext/S2589-0042%2821%2900857-9
  - LiquidCNA jointly analyzes one patient's longitudinal low-pass WGS CNA profiles to estimate sample tumor fraction and the proportion of tumor-derived DNA attributed to a dominant emerging or contracting CNA-defined subclone. It does more than label regions as shared or changed.
  - The authors report lower reliability at low tumor purity and recommend careful review; their paper advises excluding samples below about 10% purity, or below about 20% for samples with 5 million reads or fewer. These are the authors' recommendations and should be evaluated against the CATS data before setting any pipeline exclusion rule.
  - Its suitability for the CATS samples needs to be tested. Its subclone estimates are model-based and should be interpreted cautiously, especially for low-TF or low-read samples.

- **Peneder et al. (2021): longitudinal CNA-profile categorization approach**
  - Peneder et al. (2021), *Multimodal analysis of cell-free DNA whole-genome sequencing for pediatric cancers with low mutational burden*: https://www.nature.com/articles/s41467-021-23445-w
  - The study used ichorCNA profiles to group longitudinal cases as having stable CNA profiles, gaining CNAs, losing CNAs, or both.
  - The longitudinal categorization used fragment-size-filtered CNA profiles and excluded unreliable or undetermined bins. The exact workflow may not transfer to the CATS data. This project does not use cfDNA fragment-size filtering; only the categorization approach should be considered for adaptation, after testing.

## 10. Analysis limitations and treatment wording

the data might not be strong enough to prove that a particular CNA causes resistance. if this is the case, this study should be framed as a explanatory analysis only.

first-line atezolizumab plus carboplatin and etoposide chemoimmunotherapy

How to mention the treatment:
	* First mention: first-line atezolizumab plus carboplatin and etoposide chemoimmunotherapy
	* Define abbreviation: atezolizumab + carboplatin + etoposide (ACE)
	* After these: ACE regimen
	* In a title use: atezolizumab-based chemoimmunotherapy

ACE regimen is an established first-line standard-of-care regimen for extensive-stage small-cell lung cancer (ES-SCLC), based on IMpower133, and it remains an FDA-approved first-line combination.

## 11. Longitudinal comparisons to consider

- The next important step would be to determine which T3 patients had CR/PR before progressing. Those patients represent acquired resistance. Patients who never responded should be classified separately as primary resistance.
  - What we cannot determine from this paper: for each T3 patient, whether they had previously achieved CR/PR, had SD, or had primary PD before progression (RECIST classification not provided).
    - That information would be extremely useful for separating acquired resistance from primary resistance
    - We cannot reliably classify patients as RECIST-defined primary vs acquired resistance, but we can create a different, valid classification based on molecular response:
    - Use the molecular-response information that we actually have (TF). A very useful secondary stratification is:
      - TF clearance at T2: baseline TF positive, then TF <3% at T2
      - Persistent TF at T2: baseline TF positive and TF remains >=3% at T2
    - The paper reports that 20/27 initially TF-positive patients cleared TF by T2, while 7 retained detectable TF. That gives us an early-response phenotype that we can legitimately analyze against subsequent CNA evolution.
    - Although TF clearance is not the same thing as a RECIST CR/PR.
      - So don’t use the term “acquired resistance”
      - Better terms
        - molecular response-relapse phenotype
        - early molecular responders vs persistent-TF patients
    - a molecular-response stratified analysis using T2 TF clearance
    - T0 -> T2 clearance -> T3 recurrence
      - Does it differ from: T0 -> T2 detectable -> T3 progression
        - one group gains more new CNAs, has larger FGA increases, or shows more arm-level changes

- **Within-patient CNA trajectory across T0, T1, T2, and T3**
  - **Scientific question:** How does each patient's CNA profile change from baseline, through treatment, to progression?
  - **Main caveat:** This is the best match to your main goal. Compare matched samples from the same patient. Low TF at T1/T2 can make a CNA harder to detect, so a missing call does not establish that the CNA disappeared.
  - **Scores:**
    - 5/5 (Scientific importance)
    - 5/5 (Relevance to the study of CNA changes around progression)
    - 4/5 (Data suitability for descriptive profiles)

- **Patient-matched T0 vs T3 CNA comparison**
  - **Scientific question:** Which CNAs are detected at both baseline and progression, only at T3, or only at T0?
  - **Main caveat:** This is the key baseline-to-progression comparison within the full trajectory analysis. Use "newly detected at T3" rather than definite "acquired": it may have been below detection at T0. Likewise, "not detected at T3" does not prove it was lost.
  - **Scores:**
    - 5/5 (Scientific importance)
    - 5/5 (Relevance to the study of CNA changes around progression)
    - 4/5 (Data suitability for descriptive, genome-wide comparison; lower for subtle or focal events)

- **Compare T0-to-T3 CNA changes between patients whose TF cleared by T2 and those whose TF persisted**
  - **Scientific question:** Do CNA changes by progression differ between these two early TF-response groups?
  - **Main caveat:** This is a useful group comparison, but the persistent-TF group is small: the paper reports 20 patients with clearance and 7 with incomplete clearance among 27 patients with detectable TF at T0. The small group limits statistical power; check how many have matched T0, T2, and T3 samples.
  - **Scores:**
    - 4/5 (Scientific importance)
    - 4/5 (Relevance to the study of CNA changes around progression)
    - 3/5 (Data suitability for descriptive comparison; low power for a reliable between-group test)
  - Or should it be T0 vs T3?
    - But stating whether newly detected CNA occurred at T1, T2 or T3
    - Need to be detected at T3 again or not?

- **T0-to-T3 CNA comparison only among patients whose TF cleared by T2**
  - **Scientific question:** What CNA changes are detected from baseline to progression among patients whose TF became undetectable at T2?
  - **Main caveat:** This is highly relevant to your question about progression after an early TF decline. It describes that subgroup but cannot establish whether its CNA pattern is different from the persistent-TF group. Undetectable TF does not mean that no cancer remains. The paper's group of 20 is not automatically the number with matched T0, T2, and T3 data; confirm the sample IDs.
  - **Scores:**
    - 4/5 (Scientific importance)
    - 5/5 (Relevance to the study of CNA changes around progression)
    - 4/5 (Data suitability for descriptive analysis, if the matched samples are available and pass QC; low power for formal inference)

- **GISTIC recurrence, run separately for each timepoint**
  - **Scientific question:** Which broad or focal CNA regions recur across different patients at each timepoint?
  - **Main caveat:** This is a cohort-level question, not a paired patient comparison. The suitability differs by timepoint and event size: T0/T3 broad recurrence is more supportable than focal recurrence; T1 and especially T2 are limited by low TF. The two-patient pilot can test the workflow, not establish recurrence.
  - **Scores:**
    - 4/5 (Scientific importance)
    - 3/5 (Relevance to the study of CNA changes around progression)
    - 3/5 (Data suitability for exploratory broad recurrence at T0/T3)
    - 2/5 (Data suitability for focal recurrence at T0/T3 and recurrence at T1)
    - 1/5 (Data suitability for recurrence at T2)

- **Baseline CNA features vs response, PFS, or OS**
  - **Scientific question:** Are CNA features at baseline associated with later clinical outcomes?
  - **Main caveat:** This requires reliable patient-level clinical outcome data linked to the CNA samples. With about 32 patients, treat findings as hypothesis-generating and avoid complex predictive models.
  - **Scores:**
    - 4/5 (Scientific importance)
    - 3/5 (Relevance to the study of CNA changes around progression)
    - 2/5 (Data suitability for outcome association)
  - What the original paper did:
    - They didn't specifically test baseline CNA calls or CNA features against response, PFS, or OS
    - They tested baseline cfDNA, TF, and mutation VAF, plus changes in those measures, against clinical outcomes; this describes the original paper and does not add VAF to this CNA-only project's analyses.
    - Your CNA-specific outcome analysis would be a different, exploratory question, if patient-level CNA and outcome data can be linked.

- **Compare ichorCNA calls with another caller, such as WisecondorX**
  - **Scientific question:** Are the CNA patterns robust to the choice of caller?
  - **Main caveat:** This is a technical sensitivity check using the same sequencing data, not independent experimental confirmation.
  - **Scores:**
    - 3/5 (Scientific importance)
    - 3/5 (Relevance to the study of CNA changes around progression)
    - 3/5 (Data suitability)

## 12. Focused analysis among T2 TF-clearance patients

**Question:** Among patients who were TF-positive at T0, had TF clearance by T2, and have a sample collected at progression (T3), what CNAs were detected from baseline through progression, and when were they first detected?

The CATS paper classified 20 of 27 patients with positive T0 TF as having clearance at T2. But those 20 are not automatically 20 patients with usable matched CNA data at every timepoint. First confirm the patient IDs and QC for T0, T1, T2, and T3.

1. **Check if the TF estimations from my samurai run match the ones in the original paper.**
2. **Define the group before inspecting the CNA changes.** Use the paper's patient-level TF classifications if available. Otherwise, Set the T0-positive and T2-clearance thresholds in advance and apply them consistently. Record how many patients also have a usable T3 progression sample.
3. **Compare each patient's samples to their own.** Use a consistent CNA-calling pipeline and the same CNA definition across timepoints. Compare shared genomic bins or harmonized regions, since segment boundaries can differ between samples.
4. **Make T0 vs T3 the main comparison.** For each region, classify it as (need to define the best classification terms):
   - detected at both T0 and T3
   - detected at T0 but not detected at T3
   - not detected at T0 but detected at T3
5. **Use T1 and T2 to describe timing.** For a region detected at T3 but not T0, check whether it was detected at T1 or T2. Report the earliest timepoint at which it was detected, along side if detected at T3. At T2, a missing CNA call may be **uncertain**, not evidence of absence: only 7 of 31 T2 samples in the paper met its positive-TF threshold, and ichorCNA warns that estimates below about 3% TF are less reliable.
6. **Describe patterns; do not claim causation.** With at most about 20 patients before accounting for missing T3 samples, treat the event counts and plots as exploratory. Call an event "first detected at T3," not "acquired at T3": it could have been present earlier below the detection limit. If you want to call this acquired resistance, also verify that the patient had a documented clinical response before progression; TF clearance alone does not establish that.

This is a **paired longitudinal CNA analysis**, not a GISTIC analysis. GISTIC would answer a different question: which CNAs recur across patients at a given timepoint.

- **Detected:** the CNA signal is sufficiently clear and supported, and there is a sufficiently reliable CNA call.
- **Not detected:** no CNA call, and the sample quality and sensitivity were adequate to assess that region. the region was assessable, but no CNA was called.
- **Uncertain:** the data are too weak or ambiguous to make either call. the signal, sample quality, or model fit is too weak to decide.
  - uncertain - call present
  - uncertain - no call
- **Missing:** there is no usable sample or data for that timepoint.

## 13. Open questions and decisions

What is the threshold for tumor fraction to classify patients as “TF clearance at T2” or “Persistent TF at T2”? TF <3% at T2?
And what would be the threshold for T0-positive?
The working T2 definitions stated above are TF <3% for clearance and TF >=3% for persistent TF among baseline TF-positive patients. Confirm that these thresholds match the paper's definitions and the available data before final classification. The baseline-positive threshold still needs to be defined from the source data or paper.

should i make any kind of filtering? based on TF, QC, read coverage, or FastQC, Picard, samtools, ichorCNA, or MultiQC outputs, or anything else? should i exclude any sample? should i trim reads? should i remove any genome region?

can i make descriptive statistics of the data (read coverage, etc.)?
