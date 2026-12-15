# AION Pixel Profile — integration notes

This branch contains a square-grid redesign for `AmirMahdiNazemi/AmirMahdiNazemi`. The existing `main` branch is preserved; review this branch before merging.

## Included

- Eight SVG cards, each generated in light and dark variants.
- Pixel-cell reveal animation using SVG SMIL only; no JavaScript, external fonts, or remote image services.
- Real GitHub metrics from the existing `scripts/kit/data.py` GraphQL report.
- A separate `scripts/pixel-profile.json` for the new identity, timeline, stack and project summaries.
- Reuses the existing Radar workflow and its `RADAR_TOKEN` fallback; generated cards are published to the existing `output` branch with `radar.svg`.

## Portrait

The current header uses an AION square monogram because no portrait file was provided. The generator is organized so a 40×40 portrait mosaic can replace the monogram later without changing the GitHub data pipeline.

## Theme behavior

The README uses GitHub's `#gh-dark-mode-only` and `#gh-light-mode-only` image fragments. This avoids relying solely on `prefers-color-scheme`, which can follow the operating system even when GitHub's own theme setting differs. See GitHub's [profile README quickstart](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/quickstart-for-writing-on-github).

## Preview and rollout

The feature branch is configured to run the existing Radar workflow after its files are pushed. It regenerates the contribution radar and all 16 pixel SVG variants, then publishes those assets to the `output` branch. The feature-branch README can be reviewed before it replaces the current profile.

## Data notes

- Contribution totals, streaks and language shares come from the existing GitHub GraphQL report.
- Language shares use GitHub's reported repository language byte sizes; they are not line-count percentages.
- Private AION projects are shown as portfolio summaries, not as public links. LAB2PHYS Releases links to the public release mirror.
