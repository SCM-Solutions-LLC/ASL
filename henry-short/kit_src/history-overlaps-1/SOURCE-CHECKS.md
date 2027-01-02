# History Overlaps, Part 1: source checks

Checked 2026-12-30 from the Mac.

## Britannica: NOT CHECKED (all five pages)

`curl` got HTTP 403 for every britannica.com URL. The in-app browser refuses britannica.com
("Claude cannot access this site"). None of these lines is confirmed here:

1. https://www.britannica.com/place/Tenochtitlan "founded c. 1325": not checked. (The earlier
   Aztec–Oxford SOURCES block, read 2026-12-14 by another session, quotes it.)
2. https://www.britannica.com/technology/guillotine "the last one in 1977": not checked.
3. https://www.britannica.com/topic/Star-Wars-film-series, release 25 May 1977: not checked.
4. https://www.britannica.com/biography/Mehmed-VI, sultanate abolished 1 Nov 1922: not checked.
5. https://www.britannica.com/topic/cuneiform "Emerging around 3200 BCE": not checked.

## Oxford: YES

6. Opened https://www.ox.ac.uk/about/organisation/history (redirects to
   https://www.ox.ac.uk/about/the-university/history). The exact wording appears:
   "There is no clear date of foundation but teaching existed at Oxford in some form in 1096."

## Wrangel Island mammoths: YES (about 4,000 years ago)

The DOI https://doi.org/10.1016/j.cell.2024.05.033 redirects to Elsevier, which blocks tool access.
The abstract was read from PubMed instead (PMID 38942016, Dehasque et al., "Temporal dynamics of
woolly mammoth genome erosion prior to extinction", Cell 2024), via NCBI E-utilities efetch:
"Woolly mammoths (Mammuthus primigenius) became isolated on Wrangel Island around 10,000 years ago
and persisted for over 200 generations before becoming extinct around 4,000 years ago."
