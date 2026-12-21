# Customer Support Death Spiral: An Interactive Economic Simulation

An educational simulator of a customer support department that is paid for out of revenue. If the business
shrinks, support capacity falls faster than ticket volume, waits grow and customers leave. A large enough
outage can tip a healthy-looking business into collapse.

**Run it:** https://jaesonarsoftware.github.io/support_spiral_simulator/

Everything runs in the browser from a single file, `support_spiral_sim.html`. Open it directly or through the
link above. The page includes the model's variables and settings, a playable simulation with a chart, the model
as an analog computer circuit, and an option to run that circuit in ngspice, an electronic circuit simulator (downloaded
from jsDelivr the first time, about 20 MB).

This is a toy model with illustrative numbers, not a forecast.

## Files

| Path | What it is |
|---|---|
| `support_spiral_sim.html` | The simulator page, self-contained |
| `index.html` | Redirects the site root to the simulator |
| `support_spiral_model.txt` | Plain-text description of the model and its equations |
| `images/` | Source images embedded in the page |
| `models/` | Earlier toy ISP economics models (Python) |
| `tools/katex/` | Regenerates the page's typeset formulas (`node build_math.js ../../support_spiral_sim.html`) |
| `tools/layout/` | Regenerates the layout of the whole-circuit diagram with ELK (`node layout_master.js ../../support_spiral_sim.html`) |

Run `npm install` in each tools folder before using it.

## License

Apache License 2.0, see `LICENSE`. Sonar and the Sonar logo are trademarks of Sonar Software Inc and are not
covered by the license. Third-party components keep their own licenses: KaTeX (MIT), the Inter font
(SIL Open Font License 1.1), elkjs (EPL-2.0, used only to compute the layout) and the EEcircuit engine
running ngspice (MIT, loaded at run time).

Images embedded in the page also keep their own licenses: the two MONIAC photographs from Wikimedia Commons
(LSE Library, no known copyright restrictions; Kaihsu Tai, public domain) and the ideal op-amp integrator diagram
([Integrator_circuit.png](https://commons.wikimedia.org/wiki/File:Integrator_circuit.png) by Rutujadeshpande,
[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)).
