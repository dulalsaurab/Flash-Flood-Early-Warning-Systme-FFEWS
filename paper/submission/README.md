# Submission preparation

- `anonymous_manuscript.docx` is the anonymous review copy, with figures and tables at the end, captions and alternative text, and continuous line numbers.
- `cover_letter_acknowledgments.docx` is a separate identifiable draft for the editor. It contains the original FFEWS acknowledgments, disclosure of prior public availability, and figure credits. Complete the date and corresponding-author details.
- `mrd-name-year.csl` adapts the CSE name-year style to list up to ten authors in each reference.
- `figures/` contains the five grayscale figure PDFs. Figure 4 is a raster map within a PDF; the other charts are vector PDFs.

Figure 4 uses the separately regenerated T=100 raster, not the unrecovered original raster. It contains 337,272 classified cells, or 286.78 km² with ellipsoidal pixel areas; this differs from the original 337,588-cell result. The anonymous manuscript explicitly distinguishes the two. Both are exploratory and include permanent water; neither is a validated flood map. The regeneration is documented in `analysis/outputs/unosat_event_exploratory_summary.json`; the raster-generation and submission-figure scripts are `analysis/scripts/11_unosat_event_experiment.py` and `analysis/scripts/12_submission_figures.py`. The intermediate rasters may require reacquisition or regeneration.

The anonymous Word file and `paper/main.tex` and `paper/main.pdf` present the same submission results, regenerated map, figure captions and alternative text. Both manuscript formats omit identifying information; named acknowledgments are in the separate cover letter. Maintain both formats when making further revisions.

The Word manuscript has approximately 3,880 words including captions, alternative text and table contents, excluding references (a conservative automated count; the journal may count differently).

Before submission: obtain editor guidance on prior public posting; confirm all authors, affiliations, consent, competing interests, funding and any recommended reviewers; verify the AI-use disclosure and tool versions; verify permissions and figure credits, including FABDEM's non-commercial licence; and review the regenerated map and tables. Anonymity cannot be guaranteed because the manuscript and project have been publicly accessible. UNOSAT map validation and matched discharge data remain unresolved, as explained in the manuscript.
