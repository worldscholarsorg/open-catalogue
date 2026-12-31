# World Scholars Open Catalogue

Every article published in the eight World Scholars journals since 2012, as open data.

World Scholars is an independent academic publisher. This repository holds the bibliographic record of its journals in formats that people and machines can read. It is rebuilt every week from the journals' own public feed.

## What you can do with it

- **Search it.** The [search page](https://worldscholarsorg.github.io/open-catalogue/) covers all eight journals at once.
- **Load a journal into your reference manager.** One BibTeX file per journal, in [`data/bibtex`](data/bibtex).
- **Analyse it.** One table, [`data/articles.csv`](data/articles.csv), with authors, year, volume, pages, links and registered DOIs.
- **Build on it.** The same records in [`data/articles.json`](data/articles.json).

## The journals

| Journal | Online ISSN | Print ISSN | BibTeX |
|---|---|---|---|
| [American Journal of Business and Management](https://www.worldscholars.org/ajbm) | 2167-9614 | 2167-9606 | [ajbm.bib](data/bibtex/ajbm.bib) |
| [American Journal of Human Ecology](https://www.worldscholars.org/ajhe) | 2167-9630 | 2167-9622 | [ajhe.bib](data/bibtex/ajhe.bib) |
| [American Journal of Humanities and Social Sciences](https://www.worldscholars.org/ajhss) | 2329-079X | 2329-0781 | [ajhss.bib](data/bibtex/ajhss.bib) |
| [American Journal of Tourism Research](https://www.worldscholars.org/ajtr) | 2168-3794 | 2168-3786 | [ajtr.bib](data/bibtex/ajtr.bib) |
| [International Journal of Community Development](https://www.worldscholars.org/ijcd) | 2330-2887 | 2330-2879 | [ijcd.bib](data/bibtex/ijcd.bib) |
| [International Journal of Cooperative Studies](https://www.worldscholars.org/ijcs) | 2168-264X | 2168-2631 | [ijcs.bib](data/bibtex/ijcs.bib) |
| [International Journal of Developing Societies](https://www.worldscholars.org/ijds) | 2168-1791 | 2168-1783 | [ijds.bib](data/bibtex/ijds.bib) |
| [Journal of Sustainable Society](https://www.worldscholars.org/jss) | 2168-2593 | 2168-2585 | [jss.bib](data/bibtex/jss.bib) |

## Results Checked

[`results-checked`](results-checked) is a proposed editorial standard: recalculate what a paper reports before it is published, and show the reader what was checked. It is a draft for comment. No article carries the mark yet.

## Data and code

[`data-and-code`](data-and-code) shows authors how to prepare the files behind a paper so that someone else can follow them.

## How the record is made

`scripts/build.py` reads the [OAI-PMH feed](https://www.worldscholars.org/index/oai) and writes every file in `data`. A DOI appears only if Crossref has it on record. If the feed returns too few records, nothing is replaced. The script needs Python 3 and no other packages.

Found a mistake? [Open a correction](../../issues/new/choose).

## Reuse

The bibliographic records are released under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The articles themselves keep their own copyright and license, shown on each article page. The documents in this repository are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

[worldscholars.org](https://www.worldscholars.org) · info@worldscholars.org
