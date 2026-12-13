# Safety-signal exploration report

## Data and cleaning
EdVyro's full fictional project-pack dataset contains 1,600 reports for eight products, November 2025–October 2026. The separate eight-row sample was not combined with this dataset because its products and schema differ. Trim whitespace, normalize case, map reaction synonyms using the supplied practice terminology (not MedDRA), validate product, date, seriousness, age group and outcome, and check duplicate report IDs. No duplicate IDs or unmapped reactions were found. Unknown age and outcome values remain unknown. Blank seriousness criteria for non-serious reports are not applicable. The full pack provides seriousness, not a separate severity scale.

## Reporting patterns
250 of 1,600 reports are serious (15.63%). Kymzora has the highest reporting count (273), while Lomarex has the highest serious-report share (54/218 = 24.77%). Physician reports number 608, pharmacist 451, patient 399 and nurse 142. Monthly counts and outcomes appear in the dashboard. See results/product_summary.csv for all products.

## Pairs that stand out
Velunex–peripheral oedema is the most frequent pair (37 reports, one serious). Lomarex–gastrointestinal haemorrhage has 33 reports, all serious, and is listed in the fictional reference. The full pair table contains counts, serious shares, listed status and proportional reporting ratios (PRR).

## Questions for expert review
Kymzora–pancreatitis (20 reports, all serious, PRR 9.72) and Velunex–syncope (12 reports, all serious, PRR 9.76) are unlisted in the supplied fictional product reference and require expert review. Corathin–pruritus and Dapralin–pruritus also meet the exploratory PRR rule (at least 3 reports and PRR at least 2), but have no serious reports. Review clinical histories, timing, alternative explanations and duplicate cases before interpreting signals. PRR compares the fraction of reports for a reaction within a product with that fraction among other products; zero comparator counts make PRR undefined. It is not a risk ratio.

## Limitations
Spontaneous reports cannot establish incidence or causation. Exposure denominators, confounders, reporting bias, underreporting and potential duplicate cases with different IDs are unknown. Small counts make PRR unstable; no statistical significance or clinical validation is claimed. Listed status is based solely on the supplied fictional reference. All data are educational and synthetic.
