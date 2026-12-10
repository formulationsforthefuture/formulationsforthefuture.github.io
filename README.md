# Formulations for the Future

Website for **Formulations for the Future: Machine Learning Theory in the Age of LLMs**,
a one-day ICLR 2027 workshop in San Francisco (workshop days: April 29–30, 2027).

Plain static HTML — no build step. GitHub Pages serves it directly from the repository root
(`.nojekyll` disables Jekyll processing).

## Structure

| Path | Purpose |
| --- | --- |
| `index.html` | Home: hero, about, research areas, tentative program, outcome |
| `cfp.html` | Call for Papers: dates, tracks, guidelines, reviewing, AI policy |
| `speakers.html` | Invited speakers |
| `organizers.html` | Organizing committee |
| `faq.html` | Frequently asked questions |
| `static/styles.css` | All styling |
| `static/script.js` | Nav, scroll reveal, hero contour animation |
| `static/images/people/` | Headshots, 512×512 square crops |

## Local preview

```
python3 -m http.server 8000
```

Then open <http://localhost:8000>.
